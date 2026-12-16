#!/usr/bin/env python3
"""Cek komparasi terjemahan ID terhadap sumber EN RimWorld (lokal, opsional).

Memeriksa:
  1. Keyed per DLC, global: key hilang (EN tanpa ID), key asing (ID tanpa EN),
     dan placeholder numerik {0}/{1}/... yang multiset-nya beda per key.
  2. DefInjected field langsung yang sederhana (label/description/dll tanpa
     titik di nama field): placeholder numerik vs teks EN di def yang sama
     (own + warisan ParentName), termasuk pemetaan tag subclass EN.

Field bertingkat/daftar (stages.0.label, rulesStrings, comps, dst.) dan token
bernama {PAWN_..}/[..] TIDAK diperiksa di sini — untuk itu tetap andalkan
report terjemahan dalam game. Token bernama memang sering berbeda secara sah
(adaptasi -nya), jadi tidak digagalkan.

Lokasi sumber EN (urutan): argumen baris perintah, env RIMWORLD_EN_SOURCE,
/storage/emulated/0/MT2/source 1.7, ../source 1.7, ../../source 1.7 relatif
terhadap repo. Tanpa sumber EN, script berhenti dengan kode 2.
"""
import collections, glob, os, re, sys, xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DLCS = ["Core", "Royalty", "Ideology", "Biotech", "Anomaly", "Odyssey"]
BRACE = re.compile(r"\{\{[^{}]*\}\}|\{[^{}]*\}")


def find_en_source():
    cands = []
    if len(sys.argv) > 1: cands.append(sys.argv[1])
    if os.environ.get("RIMWORLD_EN_SOURCE"): cands.append(os.environ["RIMWORLD_EN_SOURCE"])
    cands += ["/storage/emulated/0/MT2/source 1.7",
              os.path.join(ROOT, "..", "source 1.7"),
              os.path.join(ROOT, "..", "..", "source 1.7")]
    for c in cands:
        if c and os.path.isdir(os.path.join(c, "Core", "Defs")):
            return c
    return None


def keyed_map(dirpath):
    out = {}
    for p in glob.glob(os.path.join(dirpath, "*.xml")):
        try: root = ET.parse(p).getroot()
        except Exception: continue
        for e in root:
            out[e.tag] = "".join(e.itertext())
    return out


def numeric_tokens(v):
    return collections.Counter(t for t in BRACE.findall(v) if re.match(r"\{\{?\d", t))


def canon(tag):
    return "JobDef" if tag.lower() == "jobdef" else tag


def folder_aliases(tag):
    out = []
    if tag.lower().startswith("creepjoiner"):
        out.append("PawnKindDef" if "FormKind" in tag else "CreepJoinerBaseDef")
    if "_" in tag:
        out.append(tag.split("_", 1)[0])
    return [a for a in out if a != tag]


def main():
    en_root = find_en_source()
    if not en_root:
        print("Sumber EN tidak ditemukan (arg/env RIMWORLD_EN_SOURCE/path default).")
        return 2
    problems = []

    # 1) Keyed
    for dlc in DLCS:
        en = keyed_map(os.path.join(en_root, dlc, "Languages", "English", "Keyed"))
        idm = keyed_map(os.path.join(ROOT, dlc, "Keyed"))
        for k in sorted(set(en) - set(idm)):
            problems.append(f"{dlc} Keyed hilang: <{k}>")
        for k in sorted(set(idm) - set(en)):
            problems.append(f"{dlc} Keyed asing: <{k}>")
        for k in sorted(set(en) & set(idm)):
            if numeric_tokens(en[k]) != numeric_tokens(idm[k]):
                problems.append(f"{dlc} Keyed numerik beda: <{k}> EN={dict(numeric_tokens(en[k]))} ID={dict(numeric_tokens(idm[k]))}")

    # 2) DefInjected field langsung: peta EN (dlc, folderType, defName, field)
    en_map = {}
    templates = {}
    templates_global = {}
    pending = []
    for dlc in DLCS:
        for p in glob.glob(os.path.join(en_root, dlc, "Defs", "**", "*.xml"), recursive=True):
            try: root = ET.parse(p).getroot()
            except Exception: continue
            cands = list(root) if root.tag == "Defs" else [root]
            for el in cands:
                nm = el.get("Name")
                if nm:
                    templates[(dlc, nm)] = el
                    templates_global.setdefault(nm, el)
                dn = (el.findtext("defName") or "").strip()
                if dn: pending.append((dlc, canon(el.tag), dn, el))

    def chain(dlc, el):
        out = [el]; seen = {id(el)}; cur = el; cur_dlc = dlc
        for _ in range(12):
            pn = cur.get("ParentName")
            if not pn: break
            nxt = templates.get((cur_dlc, pn))
            if nxt is None: nxt = templates_global.get(pn)
            if nxt is None or id(nxt) in seen: break
            seen.add(id(nxt)); out.append(nxt); cur = nxt
        return out

    for dlc, tag, dn, el in pending:
        for folder in [tag] + folder_aliases(tag):
            for node in chain(dlc, el):
                for ch in node:
                    if len(ch) == 0 and ch.tag != "defName":
                        en_map.setdefault((dlc, folder, dn, ch.tag), "".join(ch.itertext()))

    for dlc in DLCS:
        base = os.path.join(ROOT, dlc, "DefInjected")
        if not os.path.isdir(base): continue
        for dtype in sorted(os.listdir(base)):
            for p in glob.glob(os.path.join(base, dtype, "*.xml")):
                try: root = ET.parse(p).getroot()
                except Exception: continue
                for e in root:
                    if len(e) or "." not in e.tag: continue
                    dn, field = e.tag.split(".", 1)
                    if "." in field: continue
                    en_v = en_map.get((dlc, dtype, dn, field))
                    if en_v is None: continue
                    if numeric_tokens(en_v) != numeric_tokens(e.text or ""):
                        problems.append(f"{dlc} DefInjected numerik beda: <{e.tag}> EN={dict(numeric_tokens(en_v))} ID={dict(numeric_tokens(e.text or ''))}")

    if problems:
        print(f"Masalah: {len(problems)}")
        for p in problems[:200]:
            print("  -", p)
        if len(problems) > 200: print(f"  ... dan {len(problems)-200} lainnya")
        return 1
    print("OK: tidak ada key hilang/asing dan tidak ada placeholder numerik beda (Keyed + DefInjected field langsung).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
