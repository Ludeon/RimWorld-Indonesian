# Changelog

Semua perubahan penting paket bahasa ini dicatat di sini.
Versi mengikuti pola `v<versi game>.<revisi>` (rilis terakhir sebelum ini: v1.7.13).

## v1.7.14 — 30 Desember 2026

Rilis untuk RimWorld 1.6 dan 1.7. Basis: **v1.7.13**. Fokus rilis ini adalah
poles istilah medis, poles teks Core dan Royalty, kejelasan teks izin
panggilan bantuan, serta sinkronisasi audit kualitas dari upstream.

### Istilah medis (Core, Royalty, Anomaly, Odyssey)

- Kaki kayu dibedakan: resep kaki utuh tetap “pasang kaki kayu”, resep
  telapak kaki menjadi “pasang telapak kaki kayu” (label, deskripsi,
  jobString, dan label hediff diselaraskan) sehingga tidak tampak
  duplikat di menu operasi.
- Lidah: teks mengangkat bagian tubuh “menghapus” → “mengangkat”.
- Anestesi: label “bius” → “berikan anestesi” beserta deskripsinya;
  ejaan “mesterilkan/menseterilkan” dibetulkan menjadi “mensterilkan”
  dan “bereproduksi”; “mengeksisi karsinoma” → “mengangkat karsinoma”.
- Laporan kerja panen organ: “memanen TargetA” → “mengambil organ dari
  TargetA”.

### Implan dan istilah Royalty

- Nama implan diselaraskan di hediff, resep, dan ThingDef: “lambung
  sterilisasi” → “lambung penawar racun”, “siklus-setengah sirkadian” →
  “siklus sirkadian setengah”, “lambung pemroses ulang” → “lambung daur
  ulang”.
- Anomaly: label inspeksi bedah dan jobString ghoul dinaturalkan.
- Odyssey: “hapus asisten pilot” → “lepas asisten pilot”;
  “Hapus duri landak” → “Angkat duri landak”.

### Poles teks Core dan Royalty

- Deskripsi Persona Core dibetulkan dari terjemahan harfiah yang keliru
  (“Di negara yang dilindungi… menjadi pemikiran yang hebat”) menjadi
  keadaan terisolasi/dorman dan pikiran yang sangat kuat.
- Resep makanan sederhana yang masih campur Inggris (“Cooking sederhana
  makanan”, “cook sederhana makanan”) → “Memasak makanan sederhana” /
  “masak makanan sederhana”; “feedstock” → “bahan baku organik”.
- Klasifier orang/hewan di rulepack seni dan tales: “sebuah [Character]”
  → “seorang [Character]”, “sebuah [Animal]” → “seekor [Animal]”,
  “sebuah [PersonJob]” → “seorang [PersonJob]”.
- Psyfocus: “pemformatan mental” → “pembentukan mental”.
- Label gelar Duke “dominan” → “dominus” dan Stellarch “bintang” →
  “stellarch”.

### Izin panggilan bantuan

- Deskripsi drop ditulis ulang agar tidak rancu dengan bantuan pasukan:
  “Minta penurunan …” → “… dijatuhkan dari orbit” (makanan, perak,
  baja, obat dunia-gemerlap).
- Teks cooldown “Masih dingin” → “Masih dalam masa tunggu”; klausul
  biaya kehormatan diperjelas.

### Audit dan sinkronisasi

- `tools/audit_quality.py` dan `tools/test_audit_quality.py` dari
  upstream digabung; istilah hubungan diseragamkan di Ideology Keyed
  (“relasi” → “hubungan” pada dua key).
- Baris status submit PR dihapus dari README.
- Tag dan aset rilis v1.7.13 tidak berubah.

### Validasi dan build

- `python3 tools/validate.py --en-dir ~/rimworld-port/en-rev893`: 1.192 XML
  diperiksa, 13.595 komentar EN dicek, 0 masalah.
- `python3 tools/check_en.py ~/rimworld-port/en-rev893`: OK.
- `python3 tools/audit_quality.py`: 0 ERROR (6 WARNING identik-sah,
  340 STYLE tidak menggagalkan).
- Build 6 DLC (`python3 tools/build_pack.py --zip`): 1.269 file, 1.193 XML,
  11 duplikat Keyed dibuang. Zip
  `RimWorld-Indonesian-Language-Pack.zip`: 2.041.380 byte,
  SHA-256 `354aea7b8d45a481648fe416d7c3a67ef7ed1077c6a20d762dd9bd73e3262836`.

## v1.7.13 — 24 Desember 2026

Rilis untuk RimWorld 1.6 dan 1.7. Basis: **v1.7.12**. Fokus rilis ini adalah
perbaikan terjemahan quest.

### Perbaikan terjemahan quest

- Template `QuestScriptDef` (Core dan semua DLC) dinaturalkan agar pesan quest
  terbaca wajar dalam Bahasa Indonesia: urutan kata benda–kata sifat
  dibalik dari pola Inggris (mis. `[complex] [complexAdj]`, “seekor anjing
  setia”, “pengungsi yang putus asa”, “permukiman terinfestasi yang hilang”
  — “yang” hanya pada pola itu dan pola pengungsi); token tata bahasa Inggris
  (`[athe]`, `[hasHave]`, `[isAre]`/`[areIs]`, `[wasWere]`, `[theirHisHer]`)
  dihapus atau kalimatnya disusun ulang; “sebuah” untuk manusia/hewan diganti
  “seorang”/“seekor”; `di [duration]` menjadi `dalam [duration]`; possessive
  `[X_possessive]` yang salah posisi diperbaiki.
- Kalke diperbaiki: “menelepon dari dekat” → “menghubungi kamu dari dekat
  sini”, “keberadaan mekanoid yang berat” → “kehadiran mekanoid dalam jumlah
  besar”, surat operasi → “Operasi tanpa izin yang merugikan…”. Nama diri
  `platAdj` berkapitalisasi benar (Apollo, Ajax, Orion, dst.), nilai
  `platform->relai` dibetulkan, dan sisa teks Inggris pada kondisional
  grammar diterjemahkan.
- Tag dan aset rilis v1.7.12 tidak berubah.

### Validasi dan build

- `python3 tools/validate.py --en-dir ~/rimworld-port/en-rev893`: 1.192 XML
  diperiksa, 13.595 komentar EN dicek, 0 masalah.
- `python3 tools/check_en.py ~/rimworld-port/en-rev893`: OK.
- Laporan terjemahan in-game (TranslationReport) bersih: semua bagian 0,
  selain 111 keyed yang memang identik sah dengan Inggris.
- Build 6 DLC (`python3 tools/build_pack.py --zip`): 1.269 file, 1.193 XML,
  11 duplikat Keyed dibuang. Zip
  `RimWorld-Indonesian-Language-Pack.zip`: 2.041.316 byte,
  SHA-256 `0014d9133b45893b8ee4b6d1eb7af5d8fcdecabf17691bc634a63928c8fad832`.

## v1.7.12 — 24 Desember 2026

Rilis untuk RimWorld 1.6 dan 1.7. Basis: **v1.7.11**. Fokus rilis ini adalah
perbaikan temuan audit P0/P2, penguatan validasi dan build, serta penyelarasan
lisensi/kredit dengan kebijakan bahasa resmi Ludeon Studios.

### Perbaikan kritis (P0)

- Escape literal ganda `\\n`/`\\t` dibersihkan (21 kemunculan) di
  `BackstoryDef.xml` dan `ThingDef.xml`.
- Duplikat Keyed lintas-DLC diselaraskan: `RitualSeatOf`,
  `MissingRequiredResearch`, dan `Nobody` kini konsisten antar-DLC.
  `TransferEntity` tetap dibedakan karena EN Core memakai `{0_label}` sedangkan
  Anomaly memakai `{0_definite}`. Build membuang 11 duplikat Keyed lintas-DLC
  dengan urutan DLC akhir ke Core sehingga DLC yang lebih akhir menang.
- `Odyssey/DefInjected/ThingDef/Buildings_Gravship.xml`: `\n\n`, spasi liar,
  `MinifiedGravEngine.label`, `PilotConsole.description`, dan kalke diperbaiki.
- `PawnRenderTreeDef` Humanlike dikonsolidasikan ke satu file kanonik
  `Core/DefInjected/PawnRenderTreeDef/PawnRenderTreeDef.xml`; file
  `PawnRenderTreeDef_Ideology.xml` dihapus. `tools/build_pack.py` memetakan
  indeks debugLabel sesuai kombinasi DLC aktif dan sudah diuji untuk semua
  32 kombinasi DLC.
- Komentar `<!-- EN: ... -->` yang tidak cocok dengan korpus EN diperbaiki
  (175 komentar), termasuk field ber-`ParentName` yang memakai nilai warisan
  efektif dan string bawaan runtime game.

### Perbaikan bahasa dan istilah (P2)

- Istilah kanonik diterapkan: `keterampilan`/`keterampilannya` menjadi
  `keahlian`/`keahliannya`, `riset` menjadi `penelitian`, `glitterworld`
  menjadi `dunia gemerlap`, `coreworld` menjadi `dunia inti`, `psylink`
  menjadi `psilink`, dan `mechanitor` menjadi `mekanitor`. Frasa kalke,
  bentuk ganda seperti "dunia dunia gemerlap", kalimat relatif `di mana`,
  serta bentuk `-nya` yang janggal dinaturalkan. Typo `gemerlaps` di
  `ResearchProjects_MusicalInstruments.xml` diperbaiki menjadi
  `dunia-dunia gemerlap`.
- Wordlist/strings (`Core/Strings`, 13 file): komentar bahasa Inggris dihapus,
  duplikat dan baris kosong dibersihkan, serta typo `menyeringu` diperbaiki
  menjadi `menyeringai`.

### Validasi dan build

- `tools/validate.py` diperluas: cek escape ganda, duplikat Keyed per-DLC dan
  lintas-DLC (dengan whitelist 11 key), duplikat DefInjected, tabrakan nama
  file output berprefix `<DLC>_`, markup/token, serta kecocokan komentar EN
  dengan korpus EN.
- `python3 tools/validate.py --en-dir ~/rimworld-port/en-rev893`: 1.192 XML
  diperiksa, 13.595 komentar EN dicek, 0 masalah.
- `python3 tools/check_en.py ~/rimworld-port/en-rev893`: OK (tidak ada key
  hilang/asing; placeholder numerik cocok).
- `git diff --check`: bersih.
- Matriks build 32 kombinasi DLC (semua subset ber-Core): lolos, termasuk
  pemetaan indeks `PawnRenderTreeDef`, `WorkSpeedGlobal.parts`, deduplikasi
  Keyed, dan pembuangan entri def `MayRequire` DLC nonaktif.
- Build 6 DLC (`python3 tools/build_pack.py --zip`): 1.269 file, 1.193 XML,
  11 duplikat Keyed dibuang. Zip
  `RimWorld-Indonesian-Language-Pack.zip`: 2.041.167 byte,
  SHA-256 `4daac726d8e0656bcc7234b8705ff8df3208c92cebca650563f6c5eff585dd65`.

### Lisensi, kredit, dan metadata

- `LICENSE` MIT dihapus. `README.md` dan `README-ID.txt` menjelaskan kebijakan
  bahasa resmi Ludeon Studios (topik forum 2933): kontribusi memberi Ludeon
  lisensi nonexclusive, transferable, perpetual, dan worldwide, dengan atau
  tanpa kredit dan tanpa kompensasi.
- `Core/LanguageInfo.xml` mencantumkan kontributor aktif (Ariq S. F.
  'Rixenses' Ibrahim dan Alki Rahmadani) serta kontributor sebelumnya (Jason
  'JulianJason' Julian, Equan 'Junwatu' P., Faryzal 'Faryzal2020' Andyko, dan
  Irsyad 'irsyad-a' Akbar) agar tampil di daftar kredit game.
- `About/About.xml`, `README-ID.txt`, dan `PROGRESS.md` diperbarui sesuai
  struktur dan cakupan terbaru.

## v1.7.11 — 19 Desember 2026

Rilis untuk RimWorld 1.6 dan 1.7. Basis: **v1.7.10**. Fokus rilis ini adalah
audit terjemahan seluruh DLC (Royalty, Ideology, Biotech, Anomaly, Odyssey):
**407 baris di 154 file** diperbaiki — 403 usulan audit + 4 label/questName
`mechhive` opsional.

### Perbaikan utama

- **Biotech (4 critical, grammar):** memulihkan nama rule/token LHS
  `sanguophage*` dan placeholder `[sanguophage*]` yang sempat diterjemahkan
  menjadi `sanguofag*`; RHS tetap memakai `sanguofag`.
- **Placeholder (12 baris high):** Anomaly 4 dan Ideology 8 baris; token/
  placeholder disamakan kembali dengan EN.
- **Odyssey — `gravship` (96 baris):** “gravitasi”/“kapal gravitasi”/
  “gragship” untuk kapal → `gravship`; `grav engine` → “mesin gravitasi”;
  `gravtech` → “teknologi gravitasi”; `grav anchor` → “jangkar gravitasi”.
  Artefak `\n\nA` pada `Buildings_Gravship.xml` dibersihkan.
- **Royalty — `gastro-analyzer` (11 baris):** “analisis gastro” →
  “penganalisis gastro” (label, deskripsi, install/remove job, typo).
- **Istilah baku lain:** `psylink` → `psilink` (6), `pakaian vakum` →
  `baju antariksa` (7), `gas racun`/`hujan racun` → `gas toksik`/`hujan toksik`
  (9), `mechanite`/`mekanik` → `mekanit` (2), `mekanis` → `mekanoid` (3),
  `sanguophage` → `sanguofag` (1), `mechhive`/label `sarang lebah` →
  `mechhive` (7).
- **Sistematis non-istilah:** `keterampilan` → `keahlian` (54), `riset` →
  `penelitian` (60), kalimat relatif `di mana` (29), kapitalisasi `kamu`
  (80 baris), `Pencarian` konteks quest → `Misi` (25), `bantuan kamu`/
  `layanan kamu` → `-mu` (6), `penyesua` → `penyesuai` (5), `terlihat` →
  `tampak` (4), dan perbaikan kalimat/placeholder lain.
- Istilah yang sudah wajar (`helm antariksa`, `mekanis` umum, `pencarian`
  non-quest, `tanah terpolusi`, `wake-up`, `in vitro`, dll.) dipertahankan.

### Glosarium

- Tambah `gastro-analyzer` → `penganalisis gastro` (Royalty).
- Tambah `mechhive` → `mechhive` (Odyssey).

### Validasi build lokal

- `python3 tools/validate.py`: 1.193 XML, 0 masalah.
- `python3 tools/check_en.py`: OK (tidak ada key hilang/asing, placeholder
  numerik cocok).
- `python3 tools/build_pack.py --zip`: build 6 DLC — 1.271 file, 1.194 XML
  valid, 0 XML rusak; zip 2.036.107 byte
  (SHA-256 `f23d003707221b9e7803f03312187ac1c90df0c40baf352e990207812c467b2a`).
- 407 baris terverifikasi ulang cocok dengan `proposals.tsv` + 4 baris
  `mechhive` opsional.

## v1.7.10 — 19 Desember 2026

Rilis untuk RimWorld 1.6 dan 1.7. Basis: **v1.7.9**. Fokus rilis ini
adalah naturalisasi kalimat tempur, interaksi sosial, transisi, dan teks
UI yang sebelumnya terasa kaku atau merupakan terjemahan literal.

### Interaksi sosial dan hewan

- Label `AnimalChat` menjadi “mengobrol dengan hewan” dan `KindWords`
  menjadi “kata-kata baik”.
- Seluruh `r_logentry` dan `rulesStrings` pada InteractionDef disusun
  ulang agar subjek, objek, dan posesif mengikuti urutan Indonesia.
  Bentuk pasif yang janggal diubah menjadi aktif.
- Frasa literal seperti “uang muka”, “membalikkan [RECIPIENT_possessive]”,
  “respon minim”, “menjadi terangsang”, dan “bercakap” diganti dengan
  padanan natural: “pendekatan itu”, “membalikkan badan”, “tanggapan
  seadanya”, “merasa tergoda”, dan “mengobrol”.
- Interaksi hewan: “mencium/meringkuk” menjadi “menggosokkan hidung/
  merapat manja”; bagian tubuh dan tindakan pelatihan diselaraskan.

### RulePack tempur dan pertempuran

- Menyusun ulang template pada `Combat_MeleeIncludes`,
  `Combat_MeleeDamageIncludes`, `Combat_WoundIncludes`,
  `Combat_SkillIncludes`, `Combat_FailIncludes`, `Combat_DeflectIncludes`,
  `Combat_Hit`, `Combat_Deflect`, `Combat_Miss`, `Combat_Dodge`,
  `Combat_RangedBase`, `Combat_RangedFire`, `Combat_RangedFire_Thrown`,
  `Combat_RangedDamage`, `Combat_RangedDeflect`, `Combat_RangedMiss`,
  `Combat_ExplosionImpact`, `Damage_*`, `DamageEvent_*`, `Maneuver_*`,
  dan `Transitions_*`.
- `damaged_past`/`destroyed_past` yang berupa kata sifat atau pasif
  diubah menjadi verba aktif transitif agar cocok dengan subjek
  `[INITIATOR_definite]`.
- `damaged_inf` pada manuver menjadi nomina aksi (“tebasan”, “tusukan”,
  “pukulan”, “cakaran”, “colekan”, “gigitan”) sehingga natural dalam
  “melancarkan ... terhadap ...” dan “menghindari ...”.
- Urutan posesif dan arah ditata ulang, misalnya
  `[WEAPON_label] [INITIATOR_possessive]`,
  `[destroyed_targets] milik [RECIPIENT_definite]`, dan
  `ke arah [RECIPIENT_definite]`.
- `[to]` dan `destroyed_suffix` disusun agar menghasilkan “menjadi
  kepingan”, “menjadi serpihan”, dan sejenisnya. Kata rusak seperti
  “tkamus”, “penggembalaan”, “karoming”, “dirindukan”, “nyaring”,
  “penumpasan”, dan “pemecahan” diperbaiki.
- Nama rule, kondisi, `p=`, urutan `<li>`, serta token `[...]`/`{...}`
  dipertahankan sesuai EN; hanya teks RHS yang dilokalkan.

### Transisi, kematian, dan efek

- Menghapus “menjadi” yang janggal sebelum `[collapsemeta]`/`[die]`.
- `collapse`/`collapsed`/`die`/`died` diganti kata natural (“ambruk”,
  “terkulai”, “meninggal”, “tewas”).
- Ledakan: “meledakkan diri”, “meletus”, urutan `[fireball]` dengan
  warna/bahan kimia, serta “serpihan/kepingan” dan “ke mana-mana”
  diperbaiki.

### Teks UI dan status

- `MainButtonDef`: memperbaiki deskripsi `Assign` yang terpotong, serta
  `Animals`, `Wildlife`, `Research`, `Quests`, dan `World`.
- `Misc_Gameplay`: `DeterioratingBecauseOf` menjadi “Sedang memburuk”,
  status pendinginan memakai “membusuk dalam {0}”, dan
  `DeterioratingDueToLackOfMaintenance` memakai “kurangnya perawatan”.

### Validasi

- `python3 tools/validate.py`: 1.193 file XML, 0 masalah.
- `python3 tools/check_en.py`: OK (tidak ada key hilang/asing;
  placeholder numerik cocok).
- Komparasi ketat EN vs ID untuk kluster RulePack yang diubah: urutan
  defName, jumlah `<li>`, LHS/kondisi/`p=`, dan multiset token sesuai.
- Build 6 DLC: 1.271 file, 1.194 XML, 0 XML rusak.
- Diuji di game dengan Core, Royalty, Biotech, dan Odyssey:
  TranslationReport menunjukkan General load errors 0 dan Def-injected
  load errors 0. Entri missing yang tersisa berasal dari mod pihak
  ketiga yang belum diterjemahkan.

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
