"""Generate PROGRESS.md dengan membandingkan nilai ke sumber EN RimWorld.

File dianggap selesai bila setiap nilai sudah berbeda dari EN
(kecuali nama satu kata yang memang sama di kedua bahasa, mis. nama
makhluk karangan, dan varian grammar kosong yang juga kosong di EN).

Selain checklist file DefInjected, script juga melaporkan:
- Cakupan Keyed terhadap EN: key yang hilang dan key asing (id yang
  tidak ada di EN), dihitung global dari semua file Keyed.
- Jumlah key DefInjected/grammar yang tidak terindeks dalam sumber EN
  statis. Sebagian besar adalah field warisan (ParentName dari def
  abstrak) yang tidak muncul sebagai elemen tersendiri di EN, jadi
  status file tidak digagalkan karenanya; pemeriksaan otoritatif
  untuk kejanggalan semacam itu adalah TranslationReport dalam game.

Lokasi sumber EN dicari dari (berurutan):
  1. Argumen baris perintah: python3 GenerateProgress.py <path-sumber-EN>
  2. Variabel lingkungan RIMWORLD_EN_SOURCE
  3. /storage/emulated/0/MT2/source 1.7
  4. ../source 1.7 dan ../../source 1.7 relatif terhadap repo

Bila sumber EN tidak ditemukan, script jatuh ke deteksi bahasa
(langdetect) seperti versi lama dan menandainya di header PROGRESS.md.
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

DLCS = ["Core", "Royalty", "Ideology", "Biotech", "Anomaly", "Odyssey"]
PROGRESS_FILE = "PROGRESS.md"


def find_en_source():
    candidates = []
    if len(sys.argv) > 1:
        candidates.append(sys.argv[1])
    if os.environ.get("RIMWORLD_EN_SOURCE"):
        candidates.append(os.environ["RIMWORLD_EN_SOURCE"])
    candidates += [
        "/storage/emulated/0/MT2/source 1.7",
        os.path.join("..", "source 1.7"),
        os.path.join("..", "..", "source 1.7"),
    ]
    for c in candidates:
        if os.path.isdir(os.path.join(c, "Core", "Defs")):
            return c
    return None


def get_all_texts_from_xml(filepath):
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()
        return [elem.text for elem in root.iter() if elem.text]
    except Exception:
        texts = []
        try:
            with open(filepath, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if line.startswith("<") and ">" in line and not line.startswith("<?"):
                        content = line.split(">", 1)[-1].rsplit("<", 1)[0].strip()
                        if content:
                            texts.append(content)
        except Exception:
            pass
        return texts


def contains_skip_translation(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as fh:
            return "<!-- SKIP_TRANSLATION -->" in fh.read()
    except Exception:
        return False


# ---------------- indeks EN ----------------
def build_en_index(en_root):
    """Kembalikan (dotted, grammar, keyed_keys, tkey_keys) dari sumber EN.

    dotted: fulltag titik -> {nilai EN} (termasuk alias berdasarkan
    atribut Class pada elemen li, mis. comps.CompProperties_X.field).
    grammar: (grup, LHS) -> {RHS EN}.
    keyed_keys: semua key Keyed EN.
    tkey_keys: "DefName.TKey.value.slateRef" dari atribut TKey.
    """
    dotted = defaultdict(set)
    grammar = defaultdict(set)
    keyed_keys = set()
    tkey_keys = set()
    for dlc in DLCS:
        for f in glob.glob(os.path.join(en_root, dlc, "Languages", "English", "Keyed", "*.xml")):
            try:
                kroot = ET.parse(f).getroot()
            except Exception:
                continue
            for ch in kroot:
                if isinstance(ch.tag, str) and len(ch) == 0:
                    keyed_keys.add(ch.tag)

    def walk(el, defname, path, counters):
        for ch in el:
            if not isinstance(ch.tag, str):
                continue
            if ch.tag == "rulesStrings":
                gbase = defname + "." + ".".join(path + ("rulesStrings",))
                for li in ch:
                    if isinstance(li.tag, str) and "->" in (li.text or ""):
                        lhs, rhs = li.text.split("->", 1)
                        grammar[(gbase, lhs)].add(rhs)
                continue
            if ch.tag == "li":
                key = (defname, path)
                idx = counters.get(key, 0)
                counters[key] = idx + 1
                walk(ch, defname, path + (f"li#{idx}",), counters)
                cls = ch.get("Class")
                if cls:
                    walk(ch, defname, path + (f"cls#{cls}",), counters)
                continue
            tkey = ch.get("TKey")
            if tkey:
                tkey_keys.add(f"{defname}.{tkey}.value.slateRef")
            if len(ch) == 0:
                if ch.tag == "defName":
                    continue
                dotted_path = re.sub(r"li#(\d+)", r"\1", ".".join(path + (ch.tag,)))
                dotted_path = re.sub(r"cls#([^.]+)", r"\1", dotted_path)
                dotted[f"{defname}.{dotted_path}"].add(ch.text or "")
            else:
                walk(ch, defname, path + (ch.tag,), counters)

    for dlc in DLCS:
        for f in glob.glob(os.path.join(en_root, dlc, "Defs", "**", "*.xml"), recursive=True):
            try:
                root = ET.parse(f).getroot()
            except Exception:
                continue
            for defel in root:
                if not isinstance(defel.tag, str):
                    continue
                dn = defel.find("defName")
                if dn is None or not dn.text:
                    continue
                walk(defel, dn.text.strip(), (), {})
    return dotted, grammar, keyed_keys, tkey_keys


def iter_id_leaves(filepath):
    """Yield ('dot', fulltag, value) atau ('gram', (grup,LHS), RHS)."""
    try:
        root = ET.parse(filepath).getroot()
    except Exception:
        return
    for ch in root:
        if not isinstance(ch.tag, str):
            continue
        if len(ch) == 0 and "." in ch.tag:
            yield "dot", ch.tag, ch.text or ""
        elif ch.tag.endswith(".rulesStrings"):
            for li in ch:
                if isinstance(li.tag, str) and "->" in (li.text or ""):
                    lhs, rhs = li.text.split("->", 1)
                    yield "gram", (ch.tag, lhs), rhs
        else:
            for sub in ch.iter():
                if isinstance(sub.tag, str) and sub.tag == "rulesStrings":
                    gbase = ch.tag.rsplit(".rulesStrings", 1)[0] + ".rulesStrings"
                    for li in sub:
                        if isinstance(li.tag, str) and "->" in (li.text or ""):
                            lhs, rhs = li.text.split("->", 1)
                            yield "gram", (gbase, lhs), rhs
                    break


TOKEN_RE = re.compile(r"\{[^{}]*\}|\[[^\]]*\]")


def is_done_value(value, en_values):
    """True bila nilai dianggap sudah diterjemahkan."""
    if en_values is None:
        return True
    if value in en_values:
        # Identik dengan EN: selesai bila varian kosong di EN, atau hanya
        # template token grammar ([verb_fired], dst.), atau label/nama
        # pendek (<=3 kata tanpa tanda kalimat) yang memang sama, atau
        # seluruh kata polosnya singkatan (mis. "Vol.").
        if any(e == "" for e in en_values):
            return True
        stripped = re.sub(r"\\[nt]", "", TOKEN_RE.sub("", value))
        if not re.search(r"[A-Za-z]", stripped):
            return True
        words = value.split()
        if len(words) == 1:
            return True
        if len(words) <= 3 and not re.search(r"[.!?]", value):
            return True
        plain = re.findall(r"[A-Za-z]+", stripped)
        abbrs = re.findall(r"([A-Za-z]+)\.(?=\s|$)", stripped)
        return bool(plain) and set(plain) <= set(abbrs)
    return bool(value and value.strip())


def main():
    xml_files = []
    for dlc in DLCS:
        folder = os.path.join(dlc, "DefInjected")
        for root, _dirs, files in os.walk(folder):
            for fn in files:
                if fn.endswith(".xml"):
                    xml_files.append(os.path.join(root, fn))
    xml_files.sort()

    en_root = find_en_source()
    mode_note = "dibandingkan ke sumber EN 1.7"
    en_dotted = en_grammar = en_keyed = en_tkey = None
    unknown_keys = set()
    unknown_by_dlc = defaultdict(set)
    if en_root:
        en_dotted, en_grammar, en_keyed, en_tkey = build_en_index(en_root)
    else:
        mode_note = "deteksi bahasa (sumber EN tidak ditemukan)"
        try:
            from langdetect import DetectorFactory, detect
            DetectorFactory.seed = 0
        except Exception:
            detect = None

    translated, untranslated = [], []
    for fp in xml_files:
        if contains_skip_translation(fp):
            translated.append(fp)
            continue
        if en_dotted is not None:
            leaves = list(iter_id_leaves(fp))
            if not leaves:
                texts = get_all_texts_from_xml(fp)
                done = bool(texts) and all(t.strip() for t in texts)
            else:
                done = True
                for kind, key, val in leaves:
                    en_vals = en_dotted.get(key) if kind == "dot" else en_grammar.get(key)
                    ukey = None
                    if kind == "dot" and key not in en_dotted and key not in en_tkey:
                        ukey = key
                    elif kind == "gram" and key not in en_grammar:
                        ukey = f"{key[0]}:{key[1]}"
                    if ukey is not None:
                        unknown_keys.add(ukey)
                        unknown_by_dlc[fp.split(os.sep)[0]].add(ukey)
                    if not is_done_value(val, en_vals):
                        done = False
                        break
            (translated if done else untranslated).append(fp)
        else:
            texts = get_all_texts_from_xml(fp)
            done = False
            if detect is not None:
                for t in texts:
                    try:
                        if detect(t.strip()) == "id":
                            done = True
                            break
                    except Exception:
                        continue
            (translated if done else untranslated).append(fp)

    # Cakupan Keyed terhadap EN (global lintas-DLC + per DLC)
    keyed_missing = keyed_foreign = None
    en_keyed_by_dlc = {}
    id_keyed_by_dlc = {}
    if en_keyed is not None:
        id_keyed = set()
        for dlc in DLCS:
            en_dlc = set()
            for kf in glob.glob(os.path.join(en_root, dlc, "Languages", "English", "Keyed", "*.xml")):
                try:
                    kroot = ET.parse(kf).getroot()
                except Exception:
                    continue
                for ch in kroot:
                    if isinstance(ch.tag, str) and len(ch) == 0:
                        en_dlc.add(ch.tag)
            en_keyed_by_dlc[dlc] = en_dlc
            id_dlc = set()
            for kf in glob.glob(os.path.join(dlc, "Keyed", "*.xml")):
                try:
                    kroot = ET.parse(kf).getroot()
                except Exception:
                    continue
                for ch in kroot:
                    if isinstance(ch.tag, str) and len(ch) == 0:
                        id_dlc.add(ch.tag)
            id_keyed_by_dlc[dlc] = id_dlc
            id_keyed |= id_dlc
        keyed_missing = sorted(en_keyed - id_keyed)
        keyed_foreign = sorted(id_keyed - en_keyed)

    total = len(xml_files)
    pct = (len(translated) / total * 100) if total else 0
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        f.write("# 📊 Progress Penerjemahan DefInjected\n\n")
        f.write(f"**Selesai:** {len(translated)} / {total} file\n")
        f.write(f"**Progres:** {pct:.2f}%\n\n")
        f.write(f"_(Dihitung dengan {mode_note}.)_\n\n")
        if keyed_missing is not None:
            f.write(f"**Keyed vs EN:** hilang {len(keyed_missing)}, asing {len(keyed_foreign)}"
                    f" ({len(en_keyed)} key EN)\n")
            if keyed_missing:
                f.write("Hilang: " + ", ".join(keyed_missing[:20]) + "\n")
            if keyed_foreign:
                f.write("Asing: " + ", ".join(keyed_foreign[:20]) + "\n")
            f.write(f"**Key DefInjected tak terindeks EN statis:** {len(unknown_keys)} "
                    "(umumnya field warisan ParentName; pemeriksaan otoritatif: "
                    "TranslationReport dalam game)\n\n")
            # Ringkasan per DLC (checklist di bawah tetap per file, terurut per path DLC)
            f.write("## Ringkasan per DLC\n\n")
            f.write("| DLC | File selesai | Total file | % | Key EN | Key hilang | Key asing | Tak terindeks |\n")
            f.write("|---|---|---|---|---|---|---|---|\n")
            for dlc in DLCS:
                done_d = sum(1 for fp in translated if fp.split(os.sep)[0] == dlc)
                tot_d = done_d + sum(1 for fp in untranslated if fp.split(os.sep)[0] == dlc)
                pct_d = (done_d / tot_d * 100) if tot_d else 0
                en_d = en_keyed_by_dlc.get(dlc, set())
                id_d = id_keyed_by_dlc.get(dlc, set())
                f.write(f"| {dlc} | {done_d} | {tot_d} | {pct_d:.2f}% | {len(en_d)} | "
                        f"{len(en_d - id_d)} | {len(id_d - en_d)} | {len(unknown_by_dlc.get(dlc, set()))} |\n")
            f.write("\n## Checklist file DefInjected\n\n")
        for fp in translated:
            f.write(f"- [x] {fp}\n")
        for fp in untranslated:
            f.write(f"- [ ] {fp}\n")
    print(f"[✓] PROGRESS.md diperbarui. {len(translated)}/{total} file selesai ({pct:.2f}%), mode: {mode_note}.")
    if keyed_missing is not None:
        print(f"    Keyed vs EN: hilang {len(keyed_missing)}, asing {len(keyed_foreign)}; "
              f"key DefInjected tak terindeks: {len(unknown_keys)}")


if __name__ == "__main__":
    main()
