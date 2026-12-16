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


def copy_tree(
    src: str,
    dst: str,
    prefix: str | None,
    seen_keyed: set[str] | None = None,
) -> tuple[int, int]:
    count = 0
    deduped = 0
    for dirpath, _dirnames, filenames in os.walk(src):
        rel = os.path.relpath(dirpath, src)
        target_dir = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(target_dir, exist_ok=True)
        for name in sorted(filenames):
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


def build(out_root: str) -> str:
    pack = os.path.join(out_root, PACK_NAME)
    if os.path.isdir(pack):
        shutil.rmtree(pack)
    lang = os.path.join(pack, "Languages", "Indonesian")
    os.makedirs(lang, exist_ok=True)

    shutil.copytree(os.path.join(ROOT, "About"), os.path.join(pack, "About"))
    for name in ("README-ID.txt", "LICENSE"):
        shutil.copy2(os.path.join(ROOT, name), os.path.join(pack, name))
    for name in ("LanguageInfo.xml", "LangIcon.png"):
        src = os.path.join(ROOT, "Core", name)
        if not os.path.exists(src):
            src = os.path.join(ROOT, name)
        shutil.copy2(src, os.path.join(lang, name))

    total = 0
    total_deduped = 0
    seen_keyed: set[str] = set()
    for dlc in DLCS:
        base = os.path.join(ROOT, dlc)
        if not os.path.isdir(base):
            print(f"lewati {dlc}: folder tidak ada", file=sys.stderr)
            continue
        prefix = None if dlc == "Core" else dlc
        for kind in ("DefInjected", "Keyed", "Strings"):
            src = os.path.join(base, kind)
            if not os.path.isdir(src):
                continue
            files_copied, deduped = copy_tree(
                src,
                os.path.join(lang, kind),
                prefix,
                seen_keyed=seen_keyed if kind == "Keyed" else None,
            )
            total += files_copied
            total_deduped += deduped
        print(f"{dlc}: selesai")

    print(f"Total file disalin: {total}")
    print(f"Key Keyed duplikat dibuang: {total_deduped}")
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
    args = parser.parse_args()

    pack = build(os.path.abspath(args.out))
    if args.zip:
        archive = shutil.make_archive(pack, "zip", os.path.dirname(pack), PACK_NAME)
        print(f"Zip: {archive}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
