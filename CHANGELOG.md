# Changelog

Semua perubahan penting paket bahasa ini dicatat di sini.
Versi mengikuti pola `v<versi game>.<revisi>` (rilis terakhir sebelum ini: v1.7.3).

## v1.7.9 — 17 Desember 2026

Rilis untuk RimWorld 1.6 dan 1.7. Satu paket mencakup **Core, Royalty,
Ideology, Biotech, Anomaly, dan Odyssey**. Nama diri, nama model mekanoid,
dan istilah rekaan dipertahankan. Sapaan resmi repo adalah **“kamu”**.

Paket rilis ini adalah build 6 DLC penuh. Untuk kombinasi DLC yang lebih
kecil, build ulang sesuai DLC yang aktif, misalnya:

```bash
python3 tools/build_pack.py --dlcs Core,Royalty,Biotech,Odyssey --zip
```

### Kelengkapan terjemahan def

- Menambah ThoughtDef yang absen (HighLife, Skullspike, VeneratedAnimals,
  WieldingNoble, PsychicArchotech, Obelisk, PsychicRitualGuilt,
  CubeWithdrawl, DeadlifeDust, BloodRage) dengan format slug-occurrence.
- Menambah stage duplikat TreesDesired/Gauranlen/BloodRage/DuplicateSickness
  dan Bulbfreak tentacle-0..4.
- Mengembalikan stage `Gauranlen_connection` yang sempat terhapus saat
  perbaikan report.
- Menambah def Odyssey/Royalty yang absen: BloodWarmer, InstallBloodWarmer,
  Gun_HellcatRifle_Unique, Plant_Fibercorn_Wild, BioferriteBurner,
  DarklightBrazier, dan grup OpportunitySite_AncientComplex_Giver.

### Kualitas bahasa: key hilang, calque, dan ejaan

- Menambah key yang hilang, antara lain `FinishesIn` (Biotech) dan key surat
  Odyssey, serta menerjemahkan sisa kalimat Inggris di RulePack buku.
- Memperbaiki calque yang janggal, misalnya “akan tiba kaki” menjadi
  “akan tiba dengan berjalan kaki”, “mendarat sekedar” menjadi
  “mendarat tersebar di seluruh area”, dan “bangku penelitian” menjadi
  “meja penelitian”.
- Menyelaraskan ejaan KBBI, misalnya `mempengaruhi` menjadi `memengaruhi`
  dan `Nafas` menjadi `Napas` di seluruh file yang terdampak.

### Audit menyeluruh teks UI (Keyed, DefInjected, tugas, dan resep)

Audit mencakup semua teks UI: Keyed, DefInjected label/description/helpText,
serta instruction/designator/workgiver/recipe/bill/job strings. Placeholder,
tag markup, `\n`, dan sisi kiri RulePack (`token->`) tidak diubah.

- Istilah kanonik `GLOSSARY.md` diterapkan konsisten, antara lain:
  Bill menjadi **pesanan**, jenazah menjadi **mayat**, Blueprint menjadi
  **cetak biru**, Uninstall menjadi keluarga **lepas/melepas**,
  archotech menjadi **arkotek**, archite menjadi **arkite**,
  darklight menjadi **cahaya gelap**, electroharvester menjadi
  **elektropemanen**, void metal menjadi **logam hampa**,
  vacstone menjadi **batu vakum**, mechtech menjadi **teknologi mek**,
  power claw menjadi **cakar tenaga**, bulb turret menjadi **turret bohlam**,
  dan distress signal menjadi **sinyal darurat**.
- Istilah Anomaly diselaraskan: Philophagy/Psychophagy menjadi
  **filofagi/psikofagi**, Psychophage menjadi **psikofag**,
  Revenant invisibility menjadi **ketakterlihatan revenant**, dan
  Horaxian invisibility menjadi **ketakterlihatan psikis gelap**.
  Nama entitas Anomaly dipertahankan identik dengan English.
- WorkGiver TransferEntity diterjemahkan **pindahkan entitas / memindahkan /
  pindahkan**; label `Mote_*` menjadi **partikel**; `arkhotech*` menjadi
  **arkoteknologi/arkoteknologis/arkotek**; `percontohan` menjadi **pilot**;
  `GENERATE` pada InstructionDef menjadi **BUAT**.
- Nama model mekanoid dipertahankan sesuai glossary, sedangkan label
  barang/resep tetap huruf kecil mengikuti English.
- Istilah serapan/UI yang wajar dipertahankan apa adanya, termasuk
  `TabLog`/`TabPlanet`/`TabOrbit`.

### Perbaikan temuan laporan FINAL-105

- Menghapus 2 key Core yang sudah tidak dipakai game:
  `PreparingWorkshopUpload` dan `WorkshopUploadStagingFailed`.
- Memperbaiki 4 error `Couldn't inject`:
  - Menghapus `Humanlike.root.children.2.children.6.debugLabel`.
  - `WorkSpeedGlobal.parts.2.label` dikembalikan ke `parts.1.label`
    untuk layout tanpa Ideology (build menyesuaikannya otomatis, lihat
    bagian build di bawah).
  - Path slateRef `ThreatReward_Raid_Joiner` diganti ke
    `root.nodes.Delay-0.node.parms.customLetterLabel/customLetterText.value.slateRef`.
- Laporan game setelah perbaikan (paket FINAL-107, isi yang sama dengan
  rilis ini): General 0, Def-injected load errors 0, Missing keyed 0,
  Def-injected missing 0, Unnecessary 0, Argument mismatch 0.
  Tersisa 108 `Keyed translations matching English` yang wajar
  (format string, singkatan, istilah serapan, dan nama fiksi).

### Build per-DLC dan tooling

- `tools/build_pack.py` kini mendukung `--dlcs` untuk memilih DLC yang
  disertakan (Core wajib). Tanpa opsi ini, semua DLC ikut seperti sebelumnya.
- Entri DefInjected untuk 7 def yang `MayRequire` Ideology/Anomaly
  (DarklightBrazier, OpportunitySite_AncientComplex_Giver,
  Plant_Fibercorn_Wild, BloodWarmer, InstallBloodWarmer,
  Gun_HellcatRifle_Unique, BioferriteBurner; total 35 entri) dibuang
  otomatis saat DLC terkait tidak disertakan, sehingga build subset DLC
  tidak memunculkan error `Found no ... to match`.
- Path Core disesuaikan otomatis dengan kombinasi DLC aktif:
  indeks `WorkSpeedGlobal.parts` dan indeks `debugLabel`
  `PawnRenderTreeDef` Humanlike digeser bila Ideology/Biotech aktif.
  Untuk itu ditambah `Core/DefInjected/PawnRenderTreeDef/PawnRenderTreeDef_Ideology.xml`.
- Metadata paket (`About/About.xml` dan `README-ID.txt`) diperbarui saat
  build agar daftar DLC yang disertakan selalu sesuai isi paket.

### Metadata dan tampilan repo

- `LanguageInfo.xml` dan `LangIcon.png` dipindah ke `Core/` mengikuti pola
  repo resmi Ludeon; salinan di root dihapus dan build membaca dari `Core/`.
- Nama tampilan diperbaiki dari “Alkirhmdni” menjadi **Alki Rahmadani**.
- `About/Preview.png` diganti bendera Indonesia polos tanpa teks.

### Verifikasi

- `python3 tools/validate.py`: 1193 XML diperiksa, 0 masalah.
- `git diff --check` bersih.
- Diuji di game dengan 6 DLC aktif (FINAL-107): seluruh kategori error,
  missing, dan unnecessary pada Translation Report bernilai 0.
