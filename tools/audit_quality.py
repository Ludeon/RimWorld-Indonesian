#!/usr/bin/env python3
"""Audit kualitas bahasa terjemahan ID RimWorld terhadap sumber EN (Keyed).

Pemeriksaan linguistik yang dipindahkan dari script audit sekali-pakai di
home (audit_kualitas.py, audit_detail.py, verb_audit.py) dan ditambah dua
pemeriksaan baru. Cek struktur/key/placeholder tetap urusan validate.py dan
check_en.py; script ini khusus soal kualitas kalimat.

Pemeriksaan:
  1. String identik EN=ID (teks nyata, bukan nama/kata tunggal).
  2. Penanda aspek/modal ID (akan/telah/sedang/dapat/bisa/adalah) yang
     tidak punya padanan di EN.
  3. Imperatif EN yang diterjemahkan jadi calque "kamu/Anda dapat|bisa".
  4. ID masih mengandung >= 2 kata Inggris umum.
  5. EN yang sama diterjemahkan berbeda-beda (inkonsistensi).
  6. Rasio panjang ID/EN janggal.
  7. Frasa janggal: melakukan pekerjaan/penelitian, mengambil
     bagian/peran/..., "di mana" relatif, "untuk + verba" tanpa "to" di EN.

Section hitungan: kata kunci, "<kata> + kata berikutnya", varian istilah.

Tiga tingkat severity:
  [ERROR]   kesalahan terjemahan nyata; satu-satunya yang menggagalkan
            --strict (imperatif calque, sisa kata Inggris, rasio janggal).
  [WARNING] perlu pemeriksaan manusia, belum tentu salah: string identik
            EN=ID dan grup inkonsistensi (EN sama, ID berbeda). Grup
            dihitung sebagai satu temuan per grup di warnings_total,
            sedangkan key anggotanya masuk unique_warning_keys — satuan
            grup dan key tidak dicampur.
  [STYLE]   statistik pola bahasa/pilihan kata (informasional).

Skema JSON: errors_total / warnings_total / style_total / combined_total
(= jumlah ketiganya), unique_error_keys, unique_warning_keys,
inconsistency_group_count. findings_total dipertahankan sebagai alias
lama (= ERROR + WARNING) untuk kompatibilitas konsumen lama; begitu juga
inconsistent_group_count (alias deprecated dari inconsistency_group_count,
nilai identik).

Cakupan v1: Keyed semua DLC (Core, Royalty, Ideology, Biotech, Anomaly,
Odyssey). DefInjected dan field bertingkat belum masuk.

Lokasi sumber EN (urutan): argumen baris perintah (eksplisit, wajib valid),
env RIMWORLD_EN_SOURCE, /storage/emulated/0/MT2/source 1.7, ../source 1.7,
../../source 1.7 relatif terhadap repo. Tanpa sumber EN, script berhenti
dengan kode 2 (seperti check_en.py).

Argumen:
  en_source        path sumber EN (opsional)
  --dlc            batasi DLC (boleh diulang / dipisah koma)
  --limit N        maks contoh per kategori (default 8)
  --show-all       tampilkan string identik mentah (tanpa filter pengecualian)
  --out PATH       tulis laporan ke file (.json untuk JSON, selain itu teks)
  --strict         exit 1 bila ada ERROR nyata ([WARNING]/[STYLE] tidak menggagalkan)

Hanya pustaka standar Python.
"""

from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLCS = ["Core", "Royalty", "Ideology", "Biotech", "Anomaly", "Odyssey"]

# Satu pasangan terjemahan: (dlc, key, teks EN, teks ID).
Pair = tuple[str, str, str, str]

BRACE_TOKEN = re.compile(r"\{\{[^{}]*\}\}|\{[^{}]*\}")
BRACKET_TOKEN = re.compile(r"\[[^\[\]]*\]")


def find_en_source(explicit: str | None) -> str | None:
    if explicit:
        return explicit if os.path.isdir(os.path.join(explicit, "Core", "Defs")) else None
    cands = []
    if os.environ.get("RIMWORLD_EN_SOURCE"):
        cands.append(os.environ["RIMWORLD_EN_SOURCE"])
    cands += [
        "/storage/emulated/0/MT2/source 1.7",
        os.path.join(ROOT, "..", "source 1.7"),
        os.path.join(ROOT, "..", "..", "source 1.7"),
    ]
    for c in cands:
        if c and os.path.isdir(os.path.join(c, "Core", "Defs")):
            return c
    return None


def keyed_map(dirpath: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in sorted(glob.glob(os.path.join(dirpath, "*.xml"))):
        try:
            root = ET.parse(p).getroot()
        except (OSError, UnicodeDecodeError, ET.ParseError):
            continue
        for e in root:
            if isinstance(e.tag, str):
                out[e.tag] = "".join(e.itertext())
    return out


def strip_tokens(text: str) -> str:
    # Nilai RimWorld memakai \n / \t literal; hurufnya jangan terhitung kata.
    text = re.sub(r"\\[nt]", " ", text)
    return BRACKET_TOKEN.sub(" ", BRACE_TOKEN.sub(" ", text))


def alpha_words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z]+", strip_tokens(text))


def is_real_text(text: str) -> bool:
    """Teks nyata: bukan cuma placeholder/tanda baca, minimal 2 kata huruf."""
    return len(alpha_words(text)) >= 2


def trunc(text: str) -> str:
    limit = 150
    text = " ".join(text.split())
    return text[:limit] + ("..." if len(text) > limit else "")


# --- padanan gramatika EN ---------------------------------------------------

def _straight_apostrophes(text: str) -> str:
    return text.replace("\u2019", "'").replace("\u2018", "'")


def has_modal(t: str) -> bool:
    return bool(re.search(
        r"\b(can't|cannot|can|could|may|might|should|must|able|possible|"
        r"allows?|enables?|lets?|permits?|permitted|capable)\b",
        _straight_apostrophes(t), re.I))


def has_fut(t: str) -> bool:
    return bool(re.search(
        r"\b(will|won't|would|shall|going to)\b|\w+'ll\b",
        _straight_apostrophes(t), re.I))


# Participle tak beraturan yang tidak berakhiran -ed/-en.
IRREGULAR_PARTICIPLES = {
    "been", "begun", "become", "beaten", "bitten", "blown", "borne",
    "bound", "broken", "built", "bought", "brought", "caught", "chosen",
    "come", "cut", "done", "drawn", "driven", "eaten", "fallen", "fed",
    "felt", "forbidden", "forgotten", "found", "fought", "frozen", "given",
    "gone", "got", "gotten", "ground", "grown", "held", "hidden", "hit",
    "hung", "kept", "known", "laid", "lain", "led", "lent", "lost", "made",
    "meant", "met", "paid", "put", "read", "run", "rung", "said", "seen",
    "sent", "set", "shaken", "shown", "shut", "spoken", "spent", "stolen",
    "stood", "struck", "stuck", "sung", "sunk", "sworn", "taken", "taught",
    "thought", "thrown", "torn", "understood", "woken", "won", "worn",
    "written",
}
# Kata berakhir -en yang bukan participle (anti false-positive has_perf).
_NON_PARTICIPLES = {"children", "ten", "when", "open", "golden"}
_PERF_ADVERBS = {
    "just", "already", "never", "ever", "recently", "also", "now", "only",
    "probably", "often", "finally", "not",
}
_PERF_AUX_S = {"it's", "he's", "she's", "who's", "that's", "there's", "here's"}


def _is_perf_aux(token: str) -> bool:
    if token in ("has", "have", "had"):
        return True
    if token.endswith("n't"):
        return token[:-3] in ("has", "have", "had")
    if token.endswith("'ve"):
        return True
    return token in _PERF_AUX_S


def _is_participle(token: str) -> bool:
    last = token.split("-")[-1]
    if last in _NON_PARTICIPLES:
        return False
    return last in IRREGULAR_PARTICIPLES or bool(re.search(r"(ed|en)$", last))


def has_perf(t: str) -> bool:
    """True bila ada aux perfect (has/have/had, *'ve, *'s, n't) + participle
    (beraturan, tak beraturan, berkata hubung, atau dengan adverb/negasi di
    antaranya: 'has just arrived', 'have not selected', 'has gone mad')."""
    tokens = re.findall(r"[a-z]+(?:['-][a-z]+)*",
                         _straight_apostrophes(t).lower())
    for i, tok in enumerate(tokens):
        if not _is_perf_aux(tok):
            continue
        for w in tokens[i + 1:i + 5]:
            if w in _PERF_ADVERBS or w.endswith("ly"):
                continue
            if _is_participle(w):
                return True
            break
    return False


def has_prog(t: str) -> bool:
    return bool(re.search(r"\b(is|are|was|were|be|been|being)\s+\w+ing\b", t, re.I))


def has_be(t: str) -> bool:
    return bool(re.search(r"\b(is|are|was|were|be|been|being|am)\b", t, re.I))


ENW = re.compile(
    r"\b(the|and|you|your|with|for|from|this|that|is|are|was|were|will|"
    r"can|have|has|not|but|of|to|in|on|at|by|as|if|when|while|there|"
    r"their|they|it|its|be|been|do|does|did|make|use|get|set|need|must|"
    r"should|would|could|may|might|into|out|up|down|over|under|only|"
    r"also|then|than|which|who|what|how|why|where|all|any|some|more|"
    r"most|less|least|each|every|other|another|same|such|very|just|"
    r"still|even|well|much|many|few|own|both|either|neither|nor|so|too|"
    r"no|yes)\b"
)

IMP = re.compile(
    r"^(Select|Click|Choose|Build|Place|Set|Use|Press|Hold|Drag|Toggle|"
    r"Enable|Disable|Open|Close|Move|Assign|Order|Equip|Wear|Haul|Mine|"
    r"Chop|Hunt|Cook|Research|Tame|Train|Rescue|Capture|Arrest|Execute|"
    r"Operate|Tend|Feed|Shear|Milk|Slaughter|Pick|Drop|Add|Remove|"
    r"Cancel|Confirm|Apply|Make|Wait|Ensure|Consider|Remember|Avoid|"
    r"Check)\b"
)

# Modal sah di kalimat EN yang sama (termasuk klausa bawahan, mis. *where
# you can plan…*): bila ada, 'Anda dapat|bisa' di ID mengangkut modal itu.
_EN_MODAL = re.compile(
    r"\b(can't|cannot|can|could|may|might|should|must|able|possible)\b", re.I)


def split_sentences(text: str) -> list[str]:
    normalized = _straight_apostrophes(
        text.replace("\\n", " ").replace("\\t", " "))
    # Pisah hanya sebelum huruf kapital/angka/placeholder agar singkatan
    # seperti 'e.g. the…' tidak terpotong di tengah.
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9{\[\"'])", normalized.strip())
    return [p.strip() for p in parts if p.strip()]


def imperative_calque(p: Pair) -> bool:
    """True bila kalimat imperatif EN diterjemahkan pada kalimat ID yang
    bersesuaian dengan calque 'kamu/Anda dapat|bisa'. Kalimat EN yang
    mengandung modal sendiri (termasuk di klausa bawahan) tidak ditandai,
    dan kalimat tanpa pasangan seindeks di ID tidak ditandai."""
    en_sents = split_sentences(p[2])
    id_sents = split_sentences(p[3])
    for idx, sent in enumerate(en_sents):
        if not IMP.match(sent):
            continue
        if _EN_MODAL.search(sent):
            continue
        if idx >= len(id_sents):
            continue
        if re.search(r"\b(Anda|kamu)\s+(dapat|bisa)\b", id_sents[idx], re.I):
            return True
    return False

KEY_WORDS = [
    "dapat", "bisa", "telah", "sudah", "sedang", "akan", "melakukan",
    "membuat", "mengambil", "memberikan", "menggunakan", "adalah", "secara",
    "yang", "untuk", "dengan", "dari", "oleh", "di mana", "kamu", "Anda",
    "mengklik", "memengaruhi", "mempengaruhi",
]
VERB_NEXT_WORDS = ["melakukan", "membuat", "mengambil", "memberikan"]

# (label, pola) — dihitung kemunculannya di teks ID Keyed, tanpa memaksa baku.
VARIANTS = [
    ("kolonis", r"\bkolonis\b"), ("penduduk", r"\bpenduduk\b"),
    ("penghuni", r"\bpenghuni\b"), ("warga", r"\bwarga\b"),
    ("penelitian", r"\bpenelitian\b"), ("riset", r"\briset\b"),
    ("pemukiman", r"\bpemukiman\b"), ("permukiman", r"\bpermukiman\b"),
    ("kafilah", r"\bkafilah\b"), ("karavan", r"\bkaravan\b"),
    ("keahlian", r"\bkeahlian\b"), ("keterampilan", r"\bketerampilan\b"),
    ("suasana hati", r"\bsuasana hati\b"), ("mood", r"\bmood\b"),
    ("mekanoid", r"\bmekanoid\b"), ("mekanik", r"\bmekanik\b"),
    ("mekanisme", r"\bmekanisme\b"),
    ("sanguofag", r"\bsanguofag\b"), ("sanguophage", r"\bsanguophage\b"),
    ("xenogerm", r"\bxenogerm\b"), ("xenogen", r"\bxenogen\b"),
    ("deathrest", r"\bdeathrest\b"),
    ("gangguan mental", r"\bgangguan mental\b"),
    ("kerusakan mental", r"\bkerusakan mental\b"),
    ("terkapar", r"\bterkapar\b"), ("tumbang", r"\btumbang\b"),
    ("zona penyimpanan", r"\bzona penyimpanan\b"),
    ("tempat penyimpanan", r"\btempat penyimpanan\b"),
    ("meja penelitian", r"\bmeja penelitian\b"),
    ("bangku penelitian", r"\bbangku penelitian\b"),
    ("designasi", r"\bdesignasi\b"), ("penandaan", r"\bpenandaan\b"),
    ("penugasan", r"\bpenugasan\b"),
    ("pekerjaan", r"\bpekerjaan\b"), ("tugas", r"\btugas\b"),
    ("job", r"\bjob\b"),
    ("merubah", r"\bmerubah\b"), ("mengubah", r"\bmengubah\b"),
    ("mempengaruhi", r"\bmempengaruhi\b"),
    ("memengaruhi", r"\bmemengaruhi\b"),
    ("praktek", r"\bpraktek\b"), ("praktik", r"\bpraktik\b"),
    ("analisa", r"\banalisa\b"), ("analisis", r"\banalisis\b"),
    ("resiko", r"\bresiko\b"), ("risiko", r"\brisiko\b"),
    ("standard", r"\bstandard\b"), ("standar", r"\bstandar\b"),
    ("aktifitas", r"\baktifitas\b"), ("aktivitas", r"\baktivitas\b"),
    ("kwalitas", r"\bkwalitas\b"), ("kualitas", r"\bkualitas\b"),
    ("sistim", r"\bsistim\b"), ("sistem", r"\bsistem\b"),
    ("ijin", r"\bijin\b"), ("izin", r"\bizin\b"),
    ("nafas", r"\bnafas\b"), ("napas", r"\bnapas\b"),
    ("obyek", r"\bobyek\b"), ("objek", r"\bobjek\b"),
    ("subyek", r"\bsubyek\b"), ("subjek", r"\bsubjek\b"),
]


def identik_pair(p: Pair, show_all: bool) -> bool:
    if p[2].strip().lower() != p[3].strip().lower():
        return False
    return True if show_all else is_real_text(p[2])


def ratio_janggal(p: Pair) -> bool:
    en_s, id_s = p[2].strip(), p[3].strip()
    if len(alpha_words(en_s)) < 5 or len(en_s) < 40:
        return False
    ratio = len(id_s) / max(1, len(en_s))
    return ratio < 0.35 or ratio > 2.8


def load_pairs(en_root: str, dlcs: list[str]) -> tuple[list[Pair], dict[str, int]]:
    """Pasangan (dlc, key, en, id) — Keyed global per DLC, seperti check_en.py."""
    pairs: list[Pair] = []
    per_dlc: dict[str, int] = {}
    for dlc in dlcs:
        en = keyed_map(os.path.join(en_root, dlc, "Languages", "English", "Keyed"))
        idn = keyed_map(os.path.join(ROOT, dlc, "Keyed"))
        n0 = len(pairs)
        for k, v in sorted(en.items()):
            if k in idn:
                pairs.append((dlc, k, v, idn[k]))
        per_dlc[dlc] = len(pairs) - n0
    return pairs, per_dlc


def count_stats(
    pairs: list[Pair],
) -> tuple[dict[str, int], dict[str, dict[str, int]], dict[str, int]]:
    """Hitungan kata kunci, '<verba> + kata berikutnya', dan varian istilah."""
    key_counts = {w: sum(1 for p in pairs
                         if re.search(rf"\b{re.escape(w)}\b", p[3], re.I))
                  for w in KEY_WORDS}
    verb_next: dict[str, dict[str, int]] = {}
    for verb in VERB_NEXT_WORDS:
        c = collections.Counter()
        for p in pairs:
            for m in re.finditer(rf"\b{verb}\s+([a-z]+)", p[3].lower()):
                c[m.group(1)] += 1
        verb_next[verb] = dict(c.most_common(20))
    variant_counts = {label: sum(1 for p in pairs if re.search(pat, p[3], re.I))
                      for label, pat in VARIANTS}
    variant_counts = {k: v for k, v in variant_counts.items() if v}
    return key_counts, verb_next, variant_counts


def build_categories(
    pairs: list[Pair], show_all: bool
) -> tuple[list[tuple[str, list[Pair], str]], list[dict[str, object]]]:
    """Kategori pemeriksaan beserta jenisnya (error/warning/style) dan grup
    EN-sama-ID-beda. Urutan: identik, aspek/modal, imperatif, sisa Inggris,
    rasio panjang, lalu frasa janggal."""
    categories: list[tuple[str, list[Pair], str]] = [
        ("IDENTIK EN=ID (tidak diterjemahkan)",
         [p for p in pairs if identik_pair(p, show_all)], "warning"),
    ]
    aspect_checks: list[tuple[str, str, object]] = [
        ("'akan' tanpa futur EN", r"\bakan\b", has_fut),
        ("'telah' tanpa perfect EN", r"\btelah\b", has_perf),
        ("'sedang' tanpa progresif EN", r"\bsedang\b", has_prog),
        ("'dapat/bisa' tanpa modal EN", r"\b(dapat|bisa)\b", has_modal),
        ("'adalah' tanpa be EN", r"\badalah\b", has_be),
    ]
    for title, pat, en_fn in aspect_checks:
        categories.append((
            title,
            [p for p in pairs
             if re.search(pat, p[3], re.I) and not en_fn(p[2])],  # type: ignore[operator]
            "style",
        ))
    categories.append((
        "Imperatif EN -> ID 'kamu/Anda dapat|bisa'",
        [p for p in pairs if imperative_calque(p)], "error"))
    categories.append((
        "ID mengandung >=2 kata Inggris umum",
        [p for p in pairs if len(ENW.findall(p[3])) >= 2
         and p[2].strip().lower() != p[3].strip().lower()], "error"))

    by_en: dict[str, collections.Counter] = collections.defaultdict(
        collections.Counter)
    keys_by_en_id: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    for dlc, k, en, idn in pairs:
        key_en = en.strip()
        if len(alpha_words(key_en)) < 4:
            continue
        by_en[key_en][idn.strip()] += 1
        keys_by_en_id[(key_en, idn.strip())].append(f"{dlc}/{k}")
    inconsistent: list[dict[str, object]] = [
        {"en": en, "variants": dict(counter),
         "keys": {v: keys_by_en_id[(en, v)] for v in counter}}
        for en, counter in by_en.items() if len(counter) >= 2
    ]
    inconsistent.sort(
        key=lambda g: (-len(g["variants"]), str(g["en"])))  # type: ignore[arg-type]

    categories.append((
        "Rasio panjang ID/EN janggal",
        [p for p in pairs if ratio_janggal(p)], "error"))
    categories += [
        ("Frasa janggal: melakukan pekerjaan",
         [p for p in pairs if "melakukan pekerjaan" in p[3].lower()],
         "style"),
        ("Frasa janggal: melakukan penelitian",
         [p for p in pairs if "melakukan penelitian" in p[3].lower()],
         "style"),
        ("Frasa janggal: mengambil bagian/peran/kesempatan/tindakan/keputusan",
         [p for p in pairs
          if re.search(r"mengambil (bagian|peran|kesempatan|tindakan|keputusan)",
                       p[3].lower())],
         "style"),
        ("Frasa janggal: di mana (relatif)",
         [p for p in pairs
          if re.search(r"\bdi mana\b(?!-mana|\s+pun)", p[3].lower())],
         "style"),
        ("Frasa janggal: untuk + verba tanpa 'to' di EN",
         [p for p in pairs
          if re.search(r"\buntuk (mem|men|meng|me|ber|di|ter)[a-z]+",
                       p[3].lower())
          and not re.search(r"\bto\b", p[2], re.I)],
         "style"),
    ]
    return categories, inconsistent


def summarize_totals(
    categories: list[tuple[str, list[Pair], str]],
    inconsistent: list[dict[str, object]],
) -> dict[str, int]:
    """Total per tingkat severity tanpa mencampur satuan.

    errors_total/warnings_total/style_total menghitung *item temuan*
    (kategori per-key; grup inkonsistensi = satu item per grup di
    warnings_total). unique_error_keys/unique_warning_keys menghitung
    *key unik* (dlc, key) — anggota grup inkonsistensi masuk
    unique_warning_keys sebagai key, dengan inconsistency_group_count
    dilaporkan terpisah sebagai jumlah grup.
    """
    errors_total = sum(len(items) for _, items, kind in categories
                       if kind == "error")
    warning_items = sum(len(items) for _, items, kind in categories
                        if kind == "warning")
    style_total = sum(len(items) for _, items, kind in categories
                      if kind == "style")
    warnings_total = warning_items + len(inconsistent)

    error_keys = {(p[0], p[1]) for _, items, kind in categories
                  if kind == "error" for p in items}
    warning_keys = {(p[0], p[1]) for _, items, kind in categories
                    if kind == "warning" for p in items}
    for group in inconsistent:
        keys = group.get("keys")
        if not isinstance(keys, dict):
            continue
        for locations in keys.values():
            if not isinstance(locations, list):
                continue
            for loc in locations:
                dlc, sep, key = str(loc).partition("/")
                if sep:
                    warning_keys.add((dlc, key))

    return {
        "errors_total": errors_total,
        "warnings_total": warnings_total,
        "style_total": style_total,
        "combined_total": errors_total + warnings_total + style_total,
        "unique_error_keys": len(error_keys),
        "unique_warning_keys": len(warning_keys),
        "inconsistency_group_count": len(inconsistent),
    }


def strict_exit_code(errors_total: int, strict: bool) -> int:
    """1 hanya bila --strict aktif dan ada ERROR nyata."""
    return 1 if strict and errors_total > 0 else 0


def render_report(
    en_root: str,
    dlcs: list[str],
    pairs: list[Pair],
    per_dlc: dict[str, int],
    categories: list[tuple[str, list[Pair], str]],
    inconsistent: list[dict[str, object]],
    key_counts: dict[str, int],
    verb_next: dict[str, dict[str, int]],
    variant_counts: dict[str, int],
    show_all: bool,
    limit: int,
    totals: dict[str, int],
) -> str:
    lines: list[str] = []
    lines.append(f"Sumber EN   : {en_root}")
    lines.append(f"Keyed pairs : {len(pairs)} " +
                 "(" + ", ".join(f"{d}={per_dlc[d]}" for d in dlcs) + ")")
    lines.append(
        f"Filter      : {'nonaktif (--show-all)' if show_all else 'pengecualian bawaan aktif'}")
    lines.append(
        f"ERROR: {totals['errors_total']} [ERROR]; "
        f"WARNING: {totals['warnings_total']} [WARNING]; "
        f"STYLE: {totals['style_total']} [STYLE]")
    lines.append(
        "(WARNING/STYLE tidak menggagalkan --strict; grup inkonsistensi "
        "dihitung per grup, terpisah dari key unik)")

    def render_pairs(title: str, items: list[Pair], kind: str) -> None:
        tag = {"error": " [ERROR]", "warning": " [WARNING]"}.get(
            kind, " [STYLE]")
        lines.append(f"\n=== {title} ({len(items)}) ==={tag}")
        for dlc, k, en, idn in items[:limit]:
            lines.append(f"  {dlc}/{k}\n    EN: {trunc(en)}\n    ID: {trunc(idn)}")
        if len(items) > limit:
            lines.append(f"  ... dan {len(items) - limit} lainnya (naikkan --limit)")

    inserted_inconsistent = False
    for title, items, kind in categories:
        if title.startswith("Rasio panjang") and not inserted_inconsistent:
            inserted_inconsistent = True
            lines.append(
                f"\n=== EN sama tapi ID berbeda-beda "
                f"({len(inconsistent)} grup) === [WARNING]")
            for g in inconsistent[:limit]:
                lines.append(f"  EN: {trunc(str(g['en']))}")
                variants = g["variants"]
                keys = g["keys"]
                assert isinstance(variants, dict) and isinstance(keys, dict)
                for variant, cnt in collections.Counter(variants).most_common():
                    contoh = ", ".join(keys[variant][:3])
                    lines.append(
                        f"    x{cnt} ID: {trunc(variant)}  [{contoh}]")
            if len(inconsistent) > limit:
                lines.append(
                    f"  ... dan {len(inconsistent) - limit} grup lainnya "
                    f"(naikkan --limit)")
        render_pairs(title, items, kind)

    lines.append("\n=== ANGKA KUNCI (kemunculan di ID) ===")
    for label in KEY_WORDS:
        lines.append(f"  {label:15} {key_counts[label]}")
    for verb in VERB_NEXT_WORDS:
        lines.append(f"\n=== '{verb}' + kata berikutnya ===")
        for word, cnt in verb_next[verb].items():
            lines.append(f"  {word:20} {cnt}")
    lines.append("\n=== VARIAN ISTILAH (kemunculan di ID Keyed) ===")
    for label, cnt in variant_counts.items():
        lines.append(f"  {label:20} {cnt}")
    return "\n".join(lines) + "\n"


def build_json_data(
    en_root: str,
    dlcs: list[str],
    pairs: list[Pair],
    per_dlc: dict[str, int],
    categories: list[tuple[str, list[Pair], str]],
    inconsistent: list[dict[str, object]],
    key_counts: dict[str, int],
    verb_next: dict[str, dict[str, int]],
    variant_counts: dict[str, int],
    show_all: bool,
    limit: int,
    totals: dict[str, int],
) -> dict[str, object]:
    return {
        "en_source": en_root,
        "dlcs": dlcs,
        "pairs_per_dlc": dict(per_dlc),
        "total_pairs": len(pairs),
        "show_all": show_all,
        "limit": limit,
        # Alias lama (deprecated): total non-STYLE = ERROR + WARNING.
        "findings_total": totals["errors_total"] + totals["warnings_total"],
        "errors_total": totals["errors_total"],
        "warnings_total": totals["warnings_total"],
        "style_total": totals["style_total"],
        "combined_total": totals["combined_total"],
        "unique_error_keys": totals["unique_error_keys"],
        "unique_warning_keys": totals["unique_warning_keys"],
        "categories": [
            {"title": t, "kind": kind, "count": len(items),
             "examples": [{"dlc": d, "key": k, "en": trunc(e), "id": trunc(i)}
                          for d, k, e, i in items[:limit]]}
            for t, items, kind in categories
        ],
        "inconsistent_en": [
            {"en": trunc(str(g["en"])), "variants": g["variants"],
             "keys": g["keys"]}
            for g in inconsistent[:limit]
        ],
        "inconsistency_group_count": totals["inconsistency_group_count"],
        # Alias lama (deprecated): nama field sebelum kanonisasi, nilai sama.
        "inconsistent_group_count": totals["inconsistency_group_count"],
        "key_counts": key_counts,
        "verb_next": verb_next,
        "variant_counts": variant_counts,
    }


def write_report(path: str, report: str, data: dict[str, object]) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    if path.lower().endswith(".json"):
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    else:
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(report)


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Audit kualitas bahasa terjemahan ID terhadap EN (Keyed).")
    p.add_argument("en_source", nargs="?", default=None,
                   help="path sumber EN (default: env RIMWORLD_EN_SOURCE / path default)")
    p.add_argument("--dlc", action="append", default=[], metavar="NAMA",
                   help="batasi DLC (boleh diulang atau dipisah koma)")
    p.add_argument("--limit", type=int, default=8,
                   help="maks contoh per kategori (default 8)")
    p.add_argument("--show-all", action="store_true",
                   help="tampilkan string identik mentah (tanpa filter pengecualian)")
    p.add_argument("--out", default=None, metavar="PATH",
                   help="tulis laporan ke file (.json untuk JSON)")
    p.add_argument("--strict", action="store_true",
                   help="exit 1 bila ada ERROR nyata (WARNING/STYLE tidak menggagalkan)")
    args = p.parse_args(argv)
    dlcs: list[str] = []
    for item in args.dlc:
        dlcs += [d.strip() for d in item.split(",") if d.strip()]
    bad = [d for d in dlcs if d not in DLCS]
    if bad:
        p.error(f"DLC tidak dikenal: {', '.join(bad)} (pilihan: {', '.join(DLCS)})")
    args.dlcs = dlcs or DLCS
    return args


def main() -> int:
    args = parse_args(sys.argv[1:])
    en_root = find_en_source(args.en_source)
    if not en_root:
        print("Sumber EN tidak ditemukan (argumen eksplisit harus valid, atau "
              "env RIMWORLD_EN_SOURCE / path default).", file=sys.stderr)
        return 2

    pairs, per_dlc = load_pairs(en_root, args.dlcs)
    show_all = args.show_all
    limit = max(0, args.limit)

    categories, inconsistent = build_categories(pairs, show_all)

    key_counts, verb_next, variant_counts = count_stats(pairs)

    totals = summarize_totals(categories, inconsistent)

    report = render_report(
        en_root, args.dlcs, pairs, per_dlc, categories, inconsistent,
        key_counts, verb_next, variant_counts, show_all, limit, totals)
    sys.stdout.write(report)

    if args.out:
        data = build_json_data(
            en_root, args.dlcs, pairs, per_dlc, categories, inconsistent,
            key_counts, verb_next, variant_counts, show_all, limit, totals)
        write_report(args.out, report, data)

    return strict_exit_code(totals["errors_total"], args.strict)


if __name__ == "__main__":
    sys.exit(main())
