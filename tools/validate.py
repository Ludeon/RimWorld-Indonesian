#!/usr/bin/env python3
"""Validasi statis repo terjemahan RimWorld Bahasa Indonesia.

Dijalankan tanpa dependensi eksternal (hanya pustaka standar Python).
Pemeriksaan:
  1. Semua file .xml dapat di-parse.
  2. Tidak ada key duplikat di dalam satu file.
  3. Tidak ada newline/tab literal atau escape ganda (\\\\n/\\\\t) di dalam nilai.
  4. Kurung kurawal { } seimbang dan token {..} tidak bersarang.
  5. Token [..] seimbang.
  6. Komentar <!-- EN: ... --> tidak memuat "--".
  7. Tag markup (*Tag)...(/Tag) dan tag kaya <color>/<b>/<i>/<size> valid & seimbang.
  8. Key Keyed tidak duplikat dalam satu DLC; duplikat lintas-DLC hanya untuk
     pasangan yang memang ada di sumber EN (lihat KEYED_SHARED_OK).
  9. Entri DefInjected (defType, tag) tidak duplikat antar-file/DLC.
 10. Nama file hasil build (prefix "<DLC>_" untuk non-Core) tidak bertabrakan.
 11. Bila sumber EN diberikan (--en-dir / RIMWORLD_EN_SOURCE), setiap komentar
     <!-- EN: ... --> harus cocok dengan korpus teks EN setelah html.unescape
     dan normalisasi whitespace. Ini mendeteksi komentar yang terisi teks ID.
"""

from __future__ import annotations

import argparse
import glob
import html
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", ".github", "tools", "About", "build"}
DLCS = ("Core", "Royalty", "Ideology", "Biotech", "Anomaly", "Odyssey")

BRACE_TOKEN = re.compile(r"\{\{[^{}]*\}\}|\{[^{}]*\}")
BRACKET_TOKEN = re.compile(r"\[[^\[\]]*\]")
MARKUP_TAG = re.compile(r"\(([*/])([^)\n]*)\)")
ALLOWED_MARKUP_TAGS = {"Threat", "Reward", "Name", "DateTime", "Gray", "SectionTitle"}
RICH_TAGS = ("color", "b", "i", "size")
EN_COMMENT = re.compile(r"<!--\s*EN:\s*(.*?)\s*-->", re.S)

# Duplikat key Keyed lintas-DLC yang juga ada di sumber EN. Build memproses
# Keyed dari DLC paling akhir ke Core sehingga DLC yang lebih akhir menang.
# Pasangan/triplet di luar daftar ini dianggap kesalahan.
KEYED_SHARED_OK = {
    "CannotEnter": {"Core", "Ideology"},
    "FinishesIn": {"Core", "Biotech"},
    "MissingRequiredResearch": {"Ideology", "Biotech"},
    "Nobody": {"Core", "Ideology"},
    "PreceptReplaceWith": {"Core", "Ideology"},
    "Required": {"Core", "Ideology"},
    "RitualOutcomeLabelAnyOfThese": {"Core", "Ideology"},
    "RitualSeatOf": {"Core", "Ideology"},
    "StartingQuality": {"Core", "Ideology"},
    "TransferEntity": {"Core", "Anomaly"},
    "ViewQuest": {"Core", "Odyssey"},
}

# String bawaan kelas C# game yang tidak muncul di XML EN, tetapi ikut
# diekspor sebagai komentar <!-- EN: ... --> untuk field tersebut.
EN_RUNTIME_DEFAULTS = {
    "{0} has been killed.",
    "Doing something.",
    "on cooldown",
}


def braces_ok(value: str) -> bool:
    rest = BRACE_TOKEN.sub("", value)
    return "{" not in rest and "}" not in rest


def brackets_ok(value: str) -> bool:
    rest = BRACKET_TOKEN.sub("", value)
    return "[" not in rest and "]" not in rest


def check_markup_and_rich_tags(rel: str, tag: str, value: str) -> list[str]:
    errors: list[str] = []
    opens: list[str] = []
    closes: list[str] = []

    for kind, name in MARKUP_TAG.findall(value):
        if name != name.strip() or name not in ALLOWED_MARKUP_TAGS:
            errors.append(f"{rel}: tag markup tidak valid '({kind}{name})' pada <{tag}>")
            continue
        if kind == "*":
            opens.append(name)
        else:
            closes.append(name)

    if sorted(opens) != sorted(closes):
        errors.append(
            f"{rel}: tag markup (*Tag)/(/Tag) tidak seimbang pada <{tag}> "
            f"(buka={opens}, tutup={closes})"
        )

    for rich_tag in RICH_TAGS:
        open_count = len(re.findall(rf"<{rich_tag}(?:\s|=|>)", value))
        close_count = len(re.findall(rf"</{rich_tag}>", value))
        if open_count != close_count:
            errors.append(
                f"{rel}: tag <{rich_tag}> tidak seimbang pada <{tag}> "
                f"(buka={open_count}, tutup={close_count})"
            )

    return errors


def iter_xml(root: str):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name.endswith(".xml"):
                yield os.path.join(dirpath, name)


def normalize_en_text(text: str) -> str:
    """Normalisasi teks EN/komentar agar perbedaan entitas/whitespace tidak false positive."""
    text = html.unescape(text)
    # \n, \t, \r literal di teks game/komentar setara whitespace untuk pencocokan.
    text = re.sub(r"\\[ntr]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def render_list(element: ET.Element, strip_items: bool = False) -> str | None:
    items = element.findall("li")
    if not items:
        return None
    rendered = []
    for item in items:
        inner = "".join(item.itertext())
        if strip_items:
            inner = inner.strip()
        rendered.append("<li>" + inner + "</li>")
    return "\n".join(rendered)


def serialize_children(element: ET.Element, strip_items: bool = False) -> str:
    """Serialisasi anak XML tanpa atribut, untuk komentar field bertingkat."""
    parts: list[str] = []
    for child in element:
        if len(child):
            inner = serialize_children(child, strip_items=strip_items)
        else:
            inner = child.text or ""
            if strip_items and child.tag == "li":
                inner = inner.strip()
        parts.append(f"<{child.tag}>{inner}</{child.tag}>")
    return "".join(parts)


def load_en_corpus(en_root: str) -> set[str]:
    corpus: set[str] = set()

    def add(text: str | None) -> None:
        if not text:
            return
        normalized = normalize_en_text(text)
        if normalized:
            corpus.add(normalized)

    def add_element_values(root: ET.Element) -> None:
        for element in root.iter():
            add(element.text)
            for strip_items in (False, True):
                rendered = render_list(element, strip_items=strip_items)
                if rendered is not None:
                    add(rendered)
            if len(element) and element.tag != "li":
                add("".join(element.itertext()))
                # Field bertingkat kecil (mis. <rules TKey=...> berisi
                # <rulesStrings>) diekspor sebagai XML tanpa atribut.
                # Batasi ukuran agar tidak membuat string raksasa dari root.
                descendants = sum(1 for _ in element.iter())
                if element.tag not in ("Defs", "LanguageData") and descendants <= 200:
                    for strip_items in (False, True):
                        add(
                            serialize_children(
                                element, strip_items=strip_items
                            )
                        )

    def_collections: list[tuple[str, ET.Element]] = []
    names: dict[tuple[str, str, str], ET.Element] = {}

    for dlc in DLCS:
        patterns = (
            os.path.join(en_root, dlc, "Languages", "English", "**", "*.xml"),
            os.path.join(en_root, dlc, "Defs", "**", "*.xml"),
        )
        for pattern in patterns:
            for path in glob.glob(pattern, recursive=True):
                try:
                    root = ET.parse(path).getroot()
                except (OSError, ET.ParseError, UnicodeDecodeError):
                    continue
                add_element_values(root)
                if "/Defs/" not in path.replace(os.sep, "/"):
                    continue
                for def_el in root:
                    if def_el.tag in ("Defs", "LanguageData"):
                        continue
                    def_collections.append((dlc, def_el))
                    name = def_el.get("Name")
                    if name:
                        names.setdefault((dlc, def_el.tag, name), def_el)

    # Warisan XML (ParentName): field daftar (mis. rulesStrings) Ras RimWorld
    # menggabungkan item induk lalu item anak. Komentar EN untuk field warisan
    # harus memuat gabungan itu, jadi tambahkan versi efektifnya ke korpus.
    def find_parent(dlc: str, def_el: ET.Element) -> ET.Element | None:
        parent_name = def_el.get("ParentName")
        if not parent_name:
            return None
        order = [dlc] + [d for d in DLCS if d != dlc]
        for candidate_dlc in order:
            found = names.get((candidate_dlc, def_el.tag, parent_name))
            if found is not None:
                return found
        return None

    def own_lists(def_el: ET.Element) -> dict[tuple[str, ...], list[str]]:
        found: dict[tuple[str, ...], list[str]] = {}

        def walk(element: ET.Element, prefix: tuple[str, ...]) -> None:
            for child in element:
                if child.tag == "li":
                    continue
                path_key = prefix + (child.tag,)
                items = [item for item in child if item.tag == "li"]
                if items:
                    found.setdefault(path_key, []).extend(
                        "".join(item.itertext()) for item in items
                    )
                elif len(child):
                    walk(child, path_key)

        walk(def_el, ())
        return found

    effective_cache: dict[int, dict[tuple[str, ...], list[str]]] = {}
    visiting: set[int] = set()

    def effective_lists(dlc: str, def_el: ET.Element) -> dict[tuple[str, ...], list[str]]:
        cached = effective_cache.get(id(def_el))
        if cached is not None:
            return cached
        if id(def_el) in visiting:
            return {}
        visiting.add(id(def_el))
        effective: dict[tuple[str, ...], list[str]] = {}
        parent = find_parent(dlc, def_el)
        if parent is not None:
            for path_key, items in effective_lists(dlc, parent).items():
                effective[path_key] = list(items)
        for path_key, items in own_lists(def_el).items():
            effective.setdefault(path_key, []).extend(items)
        visiting.discard(id(def_el))
        effective_cache[id(def_el)] = effective
        return effective

    for dlc, def_el in def_collections:
        if not def_el.get("ParentName"):
            continue
        for items in effective_lists(dlc, def_el).values():
            rendered = "\n".join(f"<li>{item}</li>" for item in items)
            add(rendered)

    for default in EN_RUNTIME_DEFAULTS:
        add(default)
    return corpus


def find_en_source(explicit: str | None) -> str | None:
    candidates = []
    if explicit:
        candidates.append(explicit)
    env = os.environ.get("RIMWORLD_EN_SOURCE")
    if env:
        candidates.append(env)
    candidates.extend(
        [
            os.path.join(ROOT, "..", "source 1.7"),
            os.path.join(ROOT, "..", "..", "source 1.7"),
            os.path.expanduser("~/rimworld-port/en-rev893"),
        ]
    )
    for candidate in candidates:
        candidate = os.path.abspath(os.path.expanduser(candidate))
        if os.path.isdir(os.path.join(candidate, "Core", "Defs")):
            return candidate
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Validasi statis repo terjemahan RimWorld.")
    parser.add_argument(
        "--en-dir",
        default=None,
        help=(
            "folder sumber EN (berisi Core/Defs). Bisa juga lewat env "
            "RIMWORLD_EN_SOURCE; tanpa sumber EN cek komentar dilewati."
        ),
    )
    args = parser.parse_args()

    files = list(iter_xml(ROOT))
    errors: list[str] = []

    keyed_occ: dict[str, list[tuple[str, str]]] = defaultdict(list)
    definj_occ: dict[tuple[str, str], list[tuple[str, str]]] = defaultdict(list)
    output_paths: dict[str, list[tuple[str, str]]] = defaultdict(list)
    en_comments: list[tuple[str, int, str]] = []

    for path in files:
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        try:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            tree = ET.fromstring(text)
        except (OSError, UnicodeDecodeError, ET.ParseError) as exc:
            errors.append(f"{rel}: XML tidak valid: {exc}")
            continue

        # 6. komentar tidak boleh memuat "--"
        for comment in re.findall(r"<!--(.*?)-->", text, flags=re.S):
            if "--" in comment:
                errors.append(f"{rel}: komentar memuat '--'")

        for match in EN_COMMENT.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            en_comments.append((rel, line, match.group(1)))

        # 2. key duplikat pada anak langsung root
        seen: set[str] = set()
        for child in tree:
            if child.tag in seen:
                errors.append(f"{rel}: key duplikat <{child.tag}>")
            seen.add(child.tag)

        # 3-5. nilai
        for element in tree.iter():
            if len(element):
                continue
            value = element.text or ""
            if "\n" in value or "\r" in value or "\t" in value:
                errors.append(f"{rel}: newline/tab literal pada <{element.tag}>")
            if re.search(r"\\\\[ntr]", value):
                errors.append(f"{rel}: escape ganda (backslash ganda) pada <{element.tag}>")

            if not braces_ok(value):
                errors.append(f"{rel}: kurung kurawal/token {{..}} tidak valid pada <{element.tag}>")

            if not brackets_ok(value):
                errors.append(f"{rel}: kurung siku/token [..] tidak valid pada <{element.tag}>")

            errors.extend(check_markup_and_rich_tags(rel, element.tag, value))

        parts = rel.split("/")
        dlc = parts[0] if parts else ""
        if dlc not in DLCS or len(parts) < 3:
            continue

        # 8. kumpulkan key Keyed
        if parts[1] == "Keyed":
            for child in tree:
                keyed_occ[child.tag].append((dlc, rel))

        # 9. kumpulkan entri DefInjected (defType, tag)
        if parts[1] == "DefInjected":
            def_type = parts[2]
            for child in tree:
                definj_occ[(def_type, child.tag)].append((dlc, rel))

    # 10. kumpulkan nama file output setelah prefix DLC
    for dlc in DLCS:
        for kind in ("DefInjected", "Strings", "Keyed"):
            prefix = "" if dlc == "Core" else f"{dlc}_"
            kind_dir = os.path.join(ROOT, dlc, kind)
            if not os.path.isdir(kind_dir):
                continue
            for dirpath, _dirnames, filenames in os.walk(kind_dir):
                sub_rel = os.path.relpath(dirpath, kind_dir)
                sub_rel = "" if sub_rel == "." else sub_rel.replace(os.sep, "/")
                for name in sorted(filenames):
                    out_name = f"{prefix}{name}" if name.endswith(".xml") else name
                    out_rel = "/".join(x for x in (kind, sub_rel, out_name) if x)
                    src_rel = os.path.relpath(
                        os.path.join(dirpath, name), ROOT
                    ).replace(os.sep, "/")
                    output_paths[out_rel].append((dlc, src_rel))

    # 8. cek duplikat Keyed
    for key, occurrences in sorted(keyed_occ.items()):
        if len(occurrences) < 2:
            continue
        # Duplikat dalam satu file sudah dilaporkan oleh cek per-file.
        if len({rel for _dlc, rel in occurrences}) == 1:
            continue
        by_dlc: dict[str, list[str]] = defaultdict(list)
        for dlc, rel in occurrences:
            by_dlc[dlc].append(rel)
        for dlc, rels in sorted(by_dlc.items()):
            if len(rels) > 1:
                errors.append(
                    f"Keyed duplikat dalam DLC {dlc}: <{key}> di {', '.join(sorted(set(rels)))}"
                )
        if len(by_dlc) > 1:
            allowed = KEYED_SHARED_OK.get(key)
            valid = (
                allowed is not None
                and set(by_dlc) == allowed
                and all(len(rels) == 1 for rels in by_dlc.values())
            )
            if not valid:
                where = ", ".join(sorted(set(rel for _dlc, rel in occurrences)))
                errors.append(
                    f"Keyed duplikat lintas-DLC tidak diizinkan: <{key}> di {where}"
                )

    # 9. cek duplikat DefInjected
    for (def_type, tag), occurrences in sorted(definj_occ.items()):
        if len(occurrences) < 2:
            continue
        rels = sorted({rel for _dlc, rel in occurrences})
        if len(rels) == 1:
            continue
        errors.append(
            f"DefInjected duplikat ({def_type}, <{tag}>) di {', '.join(rels)}"
        )

    # 10. cek tabrakan path output build
    for out_rel, sources in sorted(output_paths.items()):
        if len(sources) > 1:
            where = ", ".join(f"{rel}" for _dlc, rel in sorted(sources))
            errors.append(f"tabrakan nama file output '{out_rel}': {where}")

    # 11. cek komentar EN terhadap korpus EN
    en_root = find_en_source(args.en_dir)
    if en_root is None:
        print("Komentar EN   : dilewati (sumber EN tidak ditemukan; pakai --en-dir)")
    else:
        corpus = load_en_corpus(en_root)
        mismatch = 0
        for rel, line, comment in en_comments:
            if normalize_en_text(comment) not in corpus:
                mismatch += 1
                errors.append(
                    f"{rel}:{line}: komentar EN tidak cocok dengan korpus EN"
                )
        print(
            f"Komentar EN   : {len(en_comments)} diperiksa, {mismatch} tidak cocok "
            f"(sumber: {en_root})"
        )

    print(f"XML diperiksa : {len(files)}")
    if errors:
        print(f"Masalah       : {len(errors)}")
        for error in errors:
            print("  -", error)
        return 1

    print("Masalah       : 0")
    print("OK: semua pemeriksaan statis lulus.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
