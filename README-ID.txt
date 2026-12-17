RimWorld Indonesian Language Pack
================================

Terjemahan Bahasa Indonesia untuk RimWorld 1.6 dan 1.7.

Isi paket
---------
- Terjemahan Core, Royalty, Ideology, Biotech, Anomaly, dan Odyssey di repo;
  DLC yang disertakan dalam paket ditentukan saat build (lihat bagian
  "DLC yang disertakan" di bawah).
- Entri duplikat antar-DLC sudah dibuang saat build.
- Nama diri, nama model mekanoid, dan istilah rekaan dipertahankan.
- Entri yang bergantung pada DLC tidak aktif dibuang otomatis saat build.

Cara pasang
-----------
1. Salin folder "RimWorld-Indonesian-Language-Pack" ke folder Mods RimWorld.
2. Aktifkan mod "RimWorld Indonesian Language Pack" di menu Mods.
3. Buka Options > Language, pilih "Bahasa Indonesia", lalu restart game.

Catatan
-------
- Bangun paket sesuai DLC yang aktif di game, misalnya:
  "python3 tools/build_pack.py --dlcs Core,Royalty,Biotech,Odyssey --zip".
  Tanpa opsi --dlcs, semua DLC (Core, Royalty, Ideology, Biotech, Anomaly,
  Odyssey) disertakan.
- Validasi statis dijalankan dengan "python3 tools/validate.py".
- Laporan terjemahan bawaan game dapat berubah tergantung versi game dan DLC
  yang aktif. Jalankan sendiri di dalam game untuk memeriksa hasil akhir.
