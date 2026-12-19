# Glosarium & Gaya Terjemahan — RimWorld Bahasa Indonesia

Acuan tunggal istilah untuk Core, Royalty, Ideology, Biotech, Anomaly, dan Odyssey dalam repo ini.
Kalau sebuah istilah belum ada di glosarium, tambahkan dulu ke tabel sebelum
dipakai di banyak file. Entri di sini mencerminkan pemakaian nyata pada pack
terjemahan yang lolos validasi statis `tools/validate.py` (14 Desember 2026).

## Gaya bahasa

- Sapa pemain dengan **“kamu”**, bukan “Anda” atau “kau”.
- Label UI, nama tombol, dan judul pendek: huruf kecil di awal, tanpa titik di akhir
  (gaya RimWorld), kecuali nama diri.
- Deskripsi dan surat: kalimat lengkap, huruf kapital di awal, diakhiri titik.
- Jangan menerjemahkan nama key, defName, sisi kiri aturan grammar (`token->`),
  atau placeholder.
- Pertahankan placeholder persis: `{0}`, `{PAWN_nameDef}`, `[deity0_name]`, `\n`, tag markup.

## Placeholder dan markup

Jangan mengubah bentuk berikut:

```text
{0}  {1}  {PAWN_nameDef}  {PAWN_label}  {PAWN_gender ? x : se}
[PAWN_nameDef]  [Community]  [Animal]
\n  \t
<color=#FF0000>...</color>  <b>...</b>  <i>...</i>
->  (p=0.5)
```

Aturan:

1. Jumlah dan ejaan placeholder harus sama dengan teks Inggris.
2. `\n` pada file bahasa adalah dua karakter (backslash + n); jangan diganti
   menjadi baris baru sungguhan di tengah nilai.
3. Untuk aturan RulePack, jangan mengubah sisi kiri `->` dan nama variabel dalam `[...]`.
4. Untuk string dengan bentuk jamak/gender, pertahankan semua cabang
   `{PAWN_gender ? ... : ...}`.

## Istilah bersama & Core

| Inggris | Indonesia | Catatan |
|---|---|---|
| pawn | pawn / kolonis | “pawn” sebagai istilah mekanik game; “kolonis” untuk pawn pemain |
| colonist | kolonis | Prose memakai “kolonis”; label faksi pemain (`pawnsPlural`) tetap “penjajah” mengikuti pack utama |
| mood | suasana hati | Judul UI: “Suasana hati” |
| research | penelitian | Tab UI: “Penelitian” |
| skill | keahlian | |
| faction | faksi | |
| caravan | karavan | Label tab UI dan prose memakai “karavan” |
| colony | koloni | |
| steel | baja | |
| silver | perak | |
| gold | emas | |
| plasteel | plasteel | Material; dipertahankan |
| uranium | uranium | Dipertahankan |
| jade | jade | Dipertahankan |
| wood | kayu | |
| chemfuel | bahan bakar kimia | |
| medicine (kategori) | obat-obatan | |
| component | komponen | |
| yayo, flake, beer | yayo, flake, beer | Nama obat dipertahankan |
| go-juice | go-juice | Dipertahankan |
| smokeleaf joint | joint smokeleaf | Dipertahankan sesuai pack utama |
| turret | turret | Kata serapan gaming; dipertahankan |
| shield | perisai | |
| weapon | senjata | |
| damage | kerusakan | Dipakai konsisten pada teks deskriptif dan label |
| armor | armor / zirah | “armor” pada label barang, “zirah” pada deskripsi prose — keduanya dipakai pack |
| Glitterworld | dunia gemerlap | Istilah lore; huruf kecil di tengah kalimat |
| coreworld | dunia inti | |
| rimworld (istilah latar) | dunia pinggiran | Bukan nama game; huruf kecil, diterjemahkan |
| RimWorld (nama game) | RimWorld | Nama permainan; pertahankan kapitalisasinya |
| mechanoid | mekanoid | Bukan “mekanik” atau “mekaanoid” |
| mech cluster | klaster mekanoid | Istilah event; konsisten dengan “klaster” |
| ancient complex | kompleks kuno | |
| ancient danger | bahaya kuno | |

## Royalty

| Inggris | Indonesia | Catatan |
|---|---|---|
| psychic | psikis | |
| psylink | psilink | Implan peningkatan psikis; jangan diterjemahkan harfiah |
| psyfocus | fokus psi | Energi hasil meditasi |
| meditation | meditasi | |
| meditation spot | tempat meditasi | |
| meditation focus | fokus meditasi | Jenis fokus (Naturist, Abstract, dll.) |
| throne | takhta | |
| throneroom | ruang takhta | Satu kata mengikuti pack utama |
| imperial / empire | kekaisaran | “Imperial” sebagai adjektiva: “kekaisaran” |
| royal | kerajaan | |
| Royal Title | gelar kerajaan | |
| title | gelar | Pada konteks gelar kerajaan: “gelar” (mis. “gelar Kesatria”) |
| permit | izin | Izin kerajaan yang dibeli dengan kehormatan |
| honor | kehormatan | Mata uang kerajaan: “Kamu memiliki 120 kehormatan” |
| reputation | reputasi | |
| colony wealth | kekayaan koloni | |
| anima tree | pohon anima | Pertahankan “anima” |
| anima grass | rumput anima | |
| neurotrainer | neurotrainer | Perangkat peningkatan keterampilan; pertahankan |
| bandit camp | kamp penjahat | |
| vertepig | vertepig | Nama hewan; pertahankan |
| cataphract | kataprak | Peralatan tempur berat kekaisaran |
| locust | belalang | Setelan tempur ringan: “setelan belalang” |
| trooper | prajurit | |
| prestige | prestise | Jenis senjata/peredam kebisingan kekaisaran |
| eltex | eltex | Bahan kristal psikis; pertahankan |
| gastro-analyzer | penganalisis gastro | Perangkat bionik; sejalan dengan “penganalisis multifungsi” di Core |
| shard | serpihan | Serpihan kristal psikis |
| lances | tombak | Senjata jarak jauh kekaisaran (tombak psikis) |
| pulse | denyut | “Psychic pulse” = denyut psikis |
| drone | drone | “Psychic drone” = drone psikis |
| soothe | menenangkan | |
| sensitivity | kepekaan | Kepekaan psikis |
| suppress | menekan / tertekan | |
| inspiration | inspirasi | |

### Ciri bawaan (traits)

| Inggris | Indonesia |
|---|---|
| ascetic | asketis |
| nudist | naturis |
| fast sleeper | pekerja cepat tidur |
| night owl | burung hantu malam |
| teetotaler | abstinen |
| body purist | pemuja tubuh murni |
| iron-willed | berjiwa besi |
| great memory | ingatan hebat |
| jogger | pelari santai |
| brawler | petarung |
| masochist | sadomasokis |
| bloodlust | haus darah |
| voidsleeper | pemeluk hampa |

## Biotech

| Inggris | Indonesia | Catatan |
|---|---|---|
| mechanite | mekanit | Mikroorganisme mekanis pembentuk/perbaikan mek |
| mech | mek | Bentuk pendek untuk mekanoid yang dikendalikan |
| mechanitor | mekanitor | Sebutan orangnya |
| mechanitor's mechs | mek mekanitor | |
| bandwidth | bandwidth | Istilah teknis UI; jangan menjadi “lebar pita” |
| mech bandwidth | bandwidth mek | |
| gestator | gestator | Mesin tempat mek ditumbuhkan; pertahankan |
| mech gestator | gestator mek | |
| gestation | gestasi | Proses pertumbuhan mek |
| subcore | subcore | Benda hasil rakitan; jangan menjadi “subinti” |
| mechlink | mechlink | Implan saraf; boleh “implan mechlink” |
| deathrest | deathrest | Mekanik tidur panjang sanguofag; pertahankan |
| deathrest casket | peti deathrest | |
| hemogen | hemogen | Dipertahankan |
| hemopump | hemopump | Dipertahankan |
| xenotype | xenotipe | |
| xenogene | xenogen | |
| xenogerm | xenogerm | Organ biologis untuk menanamkan xenogen |
| xenogermination | xenogerminasi | Proses menanamkan xenogerm |
| archite | arkite | Konsisten dengan “arkotek” |
| archotech | arkotek | Teknologi/entitas sangat maju |
| endogene | endogen | |
| gene | gen | |
| genepack | paket gen | |
| gene bank | bank gen | |
| growth vat | tabung pertumbuhan | |
| growth moment | momen pertumbuhan | |
| learning desire | keinginan belajar | |
| pollution | polusi | |
| tox gas | gas toksik | |
| toxic fallout | hujan toksik | |
| toxifier | toksifier | Pertahankan pada “generator toksifier” |
| wastepack | paket limbah | |
| toxic wastepack | paket limbah beracun | |
| recharger | pengisi ulang | Mengikuti pack utama |
| mech recharger | pengisi ulang mek | |
| large mech recharger | pengisi ulang mek besar | |
| mech charger | pengisi ulang mek | |
| feral | liar | “Feral mechanoid” = mekanoid liar |
| dormant | dorman | |
| overseer | pengawas | Kecuali konteksnya jelas mekanitor |
| control group | grup kendali | |
| mech work mode | mode kerja mek | |
| mech lord | lord mek | “Lord” adalah istilah AI; pertahankan |
| mechtech | teknologi mek | Tingkat: dasar, standar, tinggi, ultra |
| exostrider | exostrider | Nama model mekanoid kuno |
| war queen | ratu perang | Sebutan umum; label model tetap `War queen` |
| war urchin | urchin perang | Sebutan umum; label model tetap `War urchin` |
| apocriton | apocriton | Nama model |
| sanguophage | sanguofag | |
| hemogen farm | peternakan hemogen | |
| deathrest capacity | kapasitas deathrest | |
| wastepack atomizer | atomizer paket limbah | |
| baby food | makanan bayi | |
| embryo | embrio | |
| ovum | ovum | Dipertahankan |

## Odyssey

| Inggris | Indonesia | Catatan |
|---|---|---|
| gravship | gravship | Kata benda kapalnya; jangan menjadi “gravitasi” |
| grav engine | mesin gravitasi | Mesin penghasil medan gravitasi gravship |
| gravtech | teknologi gravitasi | Riset: dasar, standar, tingkat lanjut |
| gravlite | gravlite | Nama material; pertahankan (seperti *plasteel*) |
| gravcore | gravcore | Komponen inti gravship; pertahankan |
| mechhive | mechhive | Pusat kecerdasan mekanoid; istilah dipertahankan |
| vacstone | batu vakum | Bukan “batu vaksin” — *vac* = vakum |
| vacsuit | baju antariksa | Pakaian pelindung untuk bertahan di ruang hampa |
| vacsuit helmet | helm antariksa | Helm untuk bernapas di ruang hampa |
| vacskin gland | kelenjar kulit vakum | Kelenjar pembentuk penghalang vakum pada kulit |
| psilocap | psilocap | Jamur obat Odyssey; pertahankan |
| heavy bridge | jembatan berat | Riset: `HeavyBridges` |
| ancient bridge | jembatan kuno | Varian kuno untuk struktur ancient Odyssey |
| ancient heavy bridge | jembatan berat kuno | Varian kuno dari *heavy bridge* |
| orbital | orbital | Dipertahankan |
| asteroid | asteroid | Dipertahankan |
| obsidian | obsidian | Dipertahankan |
| bridge | jembatan | |
| foundation | fondasi | |

## Istilah quest & event

| Inggris | Indonesia |
|---|---|
| quest | misi |
| quest part | bagian misi |
| reward | hadiah |
| wanderer | pengembara |
| abasia | abasia (penyakit kelumpuhan) |
| refugee | pengungsi |
| laborer | pekerja |
| lodger | tamu menginap |
| psychic emanation | pancaran psikis |
| monument | monumen |
| ceremonial | upacara |

## Nama diri

Nama berikut dipertahankan sebagai nama diri (huruf awal kapital di tengah
kalimat, huruf kecil saat menjadi label):

- **Xenotipe:** Impid, Yttakin, Pigskin, Waster, Dirtmole, Genie, Hussar,
  Highmate, Neanderthal, Sanguophage.
- **Model mek:** Agrihand, Constructoid, Lifter, Cleansweeper, Fabricor,
  Paramedic, Militor, Scorcher, Tesseron, Legionary, Centurion, Diabolus,
  Scyther, Lancer, Pikeman, Centipede, Termite, Tunneler, War queen,
  Apocriton, War urchin, Cyclops.

Kalau nama model muncul sebagai label barang/resep, gunakan huruf kecil
sesuai gaya RimWorld: `scyther`, `lancer`, `pikeman`, `cyclops`.

## Catatan spesifik

- **“honor”** sebagai mata uang kerajaan: “kehormatan”.
- **“title”** pada gelar kerajaan: “gelar”.
- **“permit”**: “izin” (mis. “izin pemanggilan”), jangan tertukar dengan “permit” bahan.
- Jangan menerjemahkan nama faksi “Empire” menjadi “Kekaisaran” bila merujuk
  nama faksi spesifik — periksa konteks pack utama dulu.
- Istilah *vac-* Odyssey berarti **vakum**, bukan vaksin.
- Kata benda kapal Odyssey adalah **gravship**; *gravitasi* hanya untuk konsep
  gaya beratnya (mis. mual gravitasi, teknologi gravitasi). Tulis `gravship`
  dengan huruf kecil, kecuali di awal kalimat.
- Istilah medis/psikis yang sama lintas DLC (deathrest, sanguofag, mekanoid)
  wajib konsisten di semua folder.

## Istilah yang belum disepakati

Tambahkan di sini sebelum dipakai:

| Inggris | Usulan | Status |
|---|---|---|
| | | |
