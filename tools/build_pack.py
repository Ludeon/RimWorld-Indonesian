#!/usr/bin/env python3
"""Bangun paket mod RimWorld dari struktur repo per-DLC.

Hasil:
  build/RimWorld-Indonesian-Language-Pack/
    About/About.xml
    About/Preview.png
    README-ID.txt
    Languages/Indonesian/
      LanguageInfo.xml
      LangIcon.png
      DefInjected/...
      Keyed/...
      Strings/...

File Core mempertahankan namanya. File DLC lain diberi awalan "<DLC>_"
agar tidak bentrok saat digabung ke satu folder bahasa.

Build bisa dibatasi ke DLC tertentu dengan --dlcs, misalnya:
  python3 tools/build_pack.py --dlcs Core,Royalty,Biotech,Odyssey

Entri DefInjected yang def-nya punya MayRequire DLC tidak aktif dibuang
otomatis, begitu pula penyesuaian indeks path Core yang bergantung pada
kombinasi DLC aktif (WorkSpeedGlobal dan PawnRenderTreeDef).
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLCS = ["Core", "Royalty", "Ideology", "Biotech", "Anomaly", "Odyssey"]
PACK_NAME = "RimWorld-Indonesian-Language-Pack"

# Def yang di source punya MayRequire DLC tertentu. Jika DLC itu tidak
# disertakan dalam build, semua entri terjemahan untuk def tersebut harus
# dibuang agar tidak memunculkan "Found no ... to match" di laporan game.
DLC_GATED_DEFS = {
    "DarklightBrazier": "Ideology",
    "OpportunitySite_AncientComplex_Giver": "Ideology",
    "Plant_Fibercorn_Wild": "Ideology",
    "BloodWarmer": "Anomaly",
    "InstallBloodWarmer": "Anomaly",
    "Gun_HellcatRifle_Unique": "Anomaly",
    "BioferriteBurner": "Anomaly",
}

# File dengan akhiran "_<DLC>.xml" hanya disertakan bila DLC tersebut aktif.
DLC_SUFFIX_RE = re.compile(r"_([A-Za-z]+)\.xml$")


def parse_dlcs(raw: str) -> list[str]:
    lookup = {dlc.lower(): dlc for dlc in DLCS}
    selected: set[str] = set()
    for part in raw.split(","):
        name = part.strip()
        if not name:
            continue
        dlc = lookup.get(name.lower())
        if dlc is None:
            raise ValueError(
                f"DLC tidak dikenal: {name!r}. Pilihan: {', '.join(DLCS)}"
            )
        selected.add(dlc)
    if "Core" not in selected:
        raise ValueError("Core wajib disertakan dalam --dlcs")
    return [dlc for dlc in DLCS if dlc in selected]


def format_dlc_list(dlcs: list[str]) -> str:
    if len(dlcs) == 1:
        return dlcs[0]
    return ", ".join(dlcs[:-1]) + ", dan " + dlcs[-1]


def copy_keyed_dedup(src_file: str, dst_file: str, seen_keys: set[str]) -> int:
    """Salin file Keyed sambil membuang key yang sudah ada dari DLC sebelumnya."""
    with open(src_file, encoding="utf-8") as handle:
        text = handle.read()

    root = ET.fromstring(text)
    orig_count = len(root)
    removed = 0
    for child in list(root):
        if child.tag in seen_keys:
            pattern = re.compile(
                rf"(?:[ \t]*<!--(?:(?!-->).)*-->[ \t]*\r?\n)?[ \t]*<{re.escape(child.tag)}>.*?</{re.escape(child.tag)}>[ \t]*\r?\n?",
                flags=re.S,
            )
            text, count = pattern.subn("", text, count=1)
            removed += count
        else:
            seen_keys.add(child.tag)

    # Pastikan hasil tetap XML yang valid dan jumlah elemen tepat
    new_root = ET.fromstring(text)
    if len(new_root) != orig_count - removed:
        raise ValueError(
            f"Deduplikasi gagal pada {src_file}: sisa {len(new_root)}, "
            f"seharusnya {orig_count - removed}"
        )
    with open(dst_file, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return removed


def file_requires_inactive_dlc(filename: str, active: set[str]) -> bool:
    match = DLC_SUFFIX_RE.search(filename)
    if not match:
        return False
    dlc = match.group(1)
    return dlc in DLCS and dlc != "Core" and dlc not in active


def copy_tree(
    src: str,
    dst: str,
    prefix: str | None,
    active: set[str],
    seen_keyed: set[str] | None = None,
) -> tuple[int, int]:
    count = 0
    deduped = 0
    for dirpath, _dirnames, filenames in os.walk(src):
        rel = os.path.relpath(dirpath, src)
        target_dir = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(target_dir, exist_ok=True)
        for name in sorted(filenames):
            if file_requires_inactive_dlc(name, active):
                continue
            if prefix and name.endswith(".xml"):
                out_name = f"{prefix}_{name}"
            else:
                out_name = name
            src_path = os.path.join(dirpath, name)
            dst_path = os.path.join(target_dir, out_name)
            if seen_keyed is not None and name.endswith(".xml"):
                deduped += copy_keyed_dedup(src_path, dst_path, seen_keyed)
            else:
                shutil.copy2(src_path, dst_path)
            count += 1
    return count, deduped


def filter_gated_defs(lang_dir: str, active: set[str]) -> tuple[int, int]:
    """Buang entri DefInjected milik def yang MayRequire DLC tidak aktif."""
    gated = {
        name for name, required in DLC_GATED_DEFS.items() if required not in active
    }
    if not gated:
        return 0, 0

    files_changed = 0
    entries_removed = 0
    def_root = os.path.join(lang_dir, "DefInjected")
    for dirpath, _dirnames, filenames in os.walk(def_root):
        for name in sorted(filenames):
            if not name.endswith(".xml"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            root = ET.fromstring(text)
            tags = [
                child.tag
                for child in root
                if child.tag.split(".", 1)[0] in gated
            ]
            if not tags:
                continue
            removed_here = 0
            for tag in tags:
                pattern = re.compile(
                    rf"(?:[ \t]*<!--(?:(?!-->).)*-->[ \t]*\r?\n)?[ \t]*<{re.escape(tag)}(?:\s[^>]*)?>.*?</{re.escape(tag)}>[ \t]*\r?\n?",
                    flags=re.S,
                )
                text, count = pattern.subn("", text, count=1)
                if count != 1:
                    raise ValueError(f"Gagal membuang {tag} dari {path}")
                removed_here += 1
            new_root = ET.fromstring(text)
            if len(new_root) != len(root) - removed_here:
                raise ValueError(
                    f"Filter def gated gagal pada {path}: sisa {len(new_root)}, "
                    f"seharusnya {len(root) - removed_here}"
                )
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            files_changed += 1
            entries_removed += removed_here
    return files_changed, entries_removed


def transform_stat_speed(lang_dir: str, active: set[str]) -> int:
    """Sesuaikan indeks WorkSpeedGlobal.parts sesuai DLC aktif."""
    path = os.path.join(lang_dir, "DefInjected", "StatDef", "StatDef.xml")
    if not os.path.exists(path):
        return 0
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    pattern = re.compile(
        r"[ \t]*<WorkSpeedGlobal\.parts\.\d+\.label>(.*?)</WorkSpeedGlobal\.parts\.\d+\.label>[ \t]*\r?\n?",
        flags=re.S,
    )
    match = pattern.search(text)
    if not match:
        return 0
    content = match.group(1)
    if "Biotech" not in active:
        new_element = ""
    else:
        index = 2 if "Ideology" in active else 1
        new_element = (
            f"  <WorkSpeedGlobal.parts.{index}.label>{content}"
            f"</WorkSpeedGlobal.parts.{index}.label>\n"
        )
    new_text = text[: match.start()] + new_element + text[match.end() :]
    ET.fromstring(new_text)
    if new_text != text:
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(new_text)
        return 1
    return 0


def transform_pawn_render_tree(lang_dir: str, active: set[str]) -> int:
    """Petakan indeks debugLabel Humanlike dari source semua-DLC ke DLC aktif.

    Source PawnRenderTreeDef.xml ditulis dengan indeks akhir saat semua DLC
    aktif (tato Ideology di indeks 0, pembedong bayi Biotech di badan indeks 2).
    Untuk build subset DLC, buang entri DLC yang tidak aktif lalu geser indeks
    berikutnya agar cocok dengan pohon render yang benar-benar dimuat game.
    """
    path = os.path.join(
        lang_dir, "DefInjected", "PawnRenderTreeDef", "PawnRenderTreeDef.xml"
    )
    if not os.path.exists(path):
        return 0
    with open(path, encoding="utf-8") as handle:
        text = handle.read()

    has_ideology = "Ideology" in active
    has_biotech = "Biotech" in active
    renames: dict[str, str | None] = {}

    # Body (root.children.0): tato Ideology (0), luka pra-pakaian (1),
    # bedong bayi Biotech (2), dasar pakaian (3), luka pasca-pakaian (4),
    # busa pemadam api (5).
    old_body = "Humanlike.root.children.0.children"
    index = 0
    if has_ideology:
        renames[f"{old_body}.0.debugLabel"] = f"{old_body}.{index}.debugLabel"
        index += 1
    else:
        renames[f"{old_body}.0.debugLabel"] = None
    renames[f"{old_body}.1.debugLabel"] = f"{old_body}.{index}.debugLabel"
    index += 1
    if has_biotech:
        renames[f"{old_body}.2.debugLabel"] = f"{old_body}.{index}.debugLabel"
        index += 1
    else:
        renames[f"{old_body}.2.debugLabel"] = None
    for old_index in (3, 4, 5):
        renames[f"{old_body}.{old_index}.debugLabel"] = (
            f"{old_body}.{index}.debugLabel"
        )
        index += 1

    # Head (root.children.2): tato kepala Ideology (0) lalu jenggot..status (1..6).
    old_head = "Humanlike.root.children.2.children"
    index = 0
    if has_ideology:
        renames[f"{old_head}.0.debugLabel"] = f"{old_head}.{index}.debugLabel"
        index += 1
    else:
        renames[f"{old_head}.0.debugLabel"] = None
    for old_index in range(1, 7):
        renames[f"{old_head}.{old_index}.debugLabel"] = (
            f"{old_head}.{index}.debugLabel"
        )
        index += 1

    keys = list(renames)
    pattern = re.compile(
        r"<(" + "|".join(re.escape(key) for key in keys) + r")>(.*?)</\1>",
        flags=re.S,
    )

    def replace(match: re.Match[str]) -> str:
        old_key = match.group(1)
        new_key = renames[old_key]
        if new_key is None:
            return ""
        return f"<{new_key}>{match.group(2)}</{new_key}>"

    new_text = pattern.sub(replace, text)
    ET.fromstring(new_text)
    if new_text != text:
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(new_text)
        return 1
    return 0


def patch_metadata(pack: str, active: list[str]) -> None:
    about_path = os.path.join(pack, "About", "About.xml")
    with open(about_path, encoding="utf-8") as handle:
        text = handle.read()
    description = (
        "Terjemahan Bahasa Indonesia untuk RimWorld 1.6 dan 1.7 oleh komunitas, "
        "mengikuti kebijakan bahasa resmi Ludeon Studios. "
        f"Paket ini mencakup {format_dlc_list(active)}. "
        "Nama diri dan istilah rekaan dipertahankan. "
        "Kredit kontributor tampil di daftar kredit game. "
        "Pilih Bahasa Indonesia di opsi bahasa."
    )
    text, count = re.subn(
        r"<description>.*?</description>",
        f"<description>{description}</description>",
        text,
        count=1,
        flags=re.S,
    )
    if count != 1:
        raise ValueError("Tag <description> tidak ditemukan di About.xml")
    ET.fromstring(text)
    with open(about_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)

    readme_path = os.path.join(pack, "README-ID.txt")
    with open(readme_path, encoding="utf-8") as handle:
        readme = handle.read().rstrip()
    marker = "\nDLC yang disertakan (build ini)\n"
    cut = readme.find(marker)
    if cut != -1:
        readme = readme[:cut].rstrip()
    readme += (
        marker
        + "---------------------------------\n"
        + ", ".join(active)
        + "\n"
    )
    with open(readme_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(readme)


def build(out_root: str, active: list[str]) -> str:
    active_set = set(active)
    pack = os.path.join(out_root, PACK_NAME)
    if os.path.isdir(pack):
        shutil.rmtree(pack)
    lang = os.path.join(pack, "Languages", "Indonesian")
    os.makedirs(lang, exist_ok=True)

    shutil.copytree(os.path.join(ROOT, "About"), os.path.join(pack, "About"))
    metadata_files = ["README-ID.txt"]
    if os.path.exists(os.path.join(ROOT, "LICENSE")):
        metadata_files.append("LICENSE")
    for name in metadata_files:
        shutil.copy2(os.path.join(ROOT, name), os.path.join(pack, name))
    for name in ("LanguageInfo.xml", "LangIcon.png"):
        src = os.path.join(ROOT, "Core", name)
        if not os.path.exists(src):
            src = os.path.join(ROOT, name)
        shutil.copy2(src, os.path.join(lang, name))

    active_dlcs: list[str] = []
    for dlc in DLCS:
        if dlc not in active_set:
            print(f"lewati {dlc}: tidak dipilih")
            continue
        if not os.path.isdir(os.path.join(ROOT, dlc)):
            print(f"lewati {dlc}: folder tidak ada", file=sys.stderr)
            continue
        active_dlcs.append(dlc)

    total = 0
    total_deduped = 0
    for dlc in active_dlcs:
        base = os.path.join(ROOT, dlc)
        prefix = None if dlc == "Core" else dlc
        for kind in ("DefInjected", "Strings"):
            src = os.path.join(base, kind)
            if not os.path.isdir(src):
                continue
            files_copied, _ = copy_tree(
                src,
                os.path.join(lang, kind),
                prefix,
                active_set,
            )
            total += files_copied

    # Keyed diproses dari DLC terakhir ke Core agar versi DLC yang lebih
    # akhir menang saat ada key yang sama (mengikuti prioritas override EN).
    seen_keyed: set[str] = set()
    for dlc in reversed(active_dlcs):
        src = os.path.join(ROOT, dlc, "Keyed")
        if not os.path.isdir(src):
            continue
        prefix = None if dlc == "Core" else dlc
        files_copied, deduped = copy_tree(
            src,
            os.path.join(lang, "Keyed"),
            prefix,
            active_set,
            seen_keyed=seen_keyed,
        )
        total += files_copied
        total_deduped += deduped

    for dlc in active_dlcs:
        print(f"{dlc}: selesai")

    gated_files, gated_entries = filter_gated_defs(lang, active_set)
    speed_changed = transform_stat_speed(lang, active_set)
    tree_changed = transform_pawn_render_tree(lang, active_set)
    patch_metadata(pack, active)

    print(f"DLC disertakan: {', '.join(active)}")
    print(f"Total file disalin: {total}")
    print(f"Key Keyed duplikat dibuang: {total_deduped}")
    print(
        f"Entri def MayRequire DLC nonaktif dibuang: {gated_entries} "
        f"dari {gated_files} file"
    )
    print(
        "Penyesuaian path Core: "
        f"WorkSpeedGlobal={'ya' if speed_changed else 'tidak'}, "
        f"PawnRenderTreeDef={'ya' if tree_changed else 'tidak'}"
    )
    print(f"Paket: {pack}")
    return pack


def main() -> int:
    parser = argparse.ArgumentParser(description="Bangun paket mod Bahasa Indonesia.")
    parser.add_argument(
        "--out",
        default=os.path.join(ROOT, "build"),
        help="folder keluaran (default: build/)",
    )
    parser.add_argument(
        "--zip",
        action="store_true",
        help="buat arsip zip di samping folder paket",
    )
    parser.add_argument(
        "--dlcs",
        default=",".join(DLCS),
        help=(
            "daftar DLC dipisah koma (default: semua; Core wajib). "
            "Contoh: Core,Royalty,Biotech,Odyssey"
        ),
    )
    args = parser.parse_args()

    try:
        active = parse_dlcs(args.dlcs)
    except ValueError as exc:
        parser.error(str(exc))

    pack = build(os.path.abspath(args.out), active)
    if args.zip:
        archive = shutil.make_archive(pack, "zip", os.path.dirname(pack), PACK_NAME)
        print(f"Zip: {archive}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
