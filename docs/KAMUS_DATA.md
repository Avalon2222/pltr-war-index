# 📒 Kamus data · PLTR War Index

Dibuat otomatis dari isi folder `data/` pada 11 Des 2026 20:07 WIB dengan `python -m src.kamus_data`. 4 berkas data, 28 kolom, 14.962 baris. Jenis kolom: 14 angka bulat, 2 angka desimal, 4 tanggal, 4 kategori, 4 teks.

| Berkas | Baris | Kolom | Jenis kolom |
|---|---:|---:|---|
| `harga_saham.csv` | 12.424 | 5 | 1 angka bulat, 2 angka desimal, 1 tanggal, 1 kategori |
| `konflik_harian.csv` | 2.465 | 15 | 13 angka bulat, 1 tanggal, 1 kategori |
| `laporan_keuangan_pltr.csv` | 25 | 2 | 1 tanggal, 1 teks |
| `peristiwa_perang.csv` | 48 | 6 | 1 tanggal, 2 kategori, 3 teks |

## `harga_saham.csv`

12.424 baris · 5 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tanggal` | tanggal | 12.424 | 1.553 | 2020-09-30 | 2026-12-04 | 2020-09-30 · 2020-10-01 · 2020-10-02 |
| `ticker` | kategori | 12.424 | 8 |  |  | GD · ITA · LMT |
| `close` | angka desimal | 12.424 | 11.164 | 6 | 779.09 | 9.5 · 9.46 · 9.2 |
| `adj_close` | angka desimal | 12.424 | 12.049 | 6 | 779.09 | 9.5 · 9.46 · 9.2 |
| `volume` | angka bulat | 12.424 | 11.366 | 158100 | 450290500 | 338584400 · 124297600 · 55018300 |

## `konflik_harian.csv`

2.465 baris · 15 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tanggal` | tanggal | 2.465 | 2.465 | 2020-01-01 | 2026-09-30 | 2020-01-01 · 2020-01-02 · 2020-01-03 |
| `korban_Rusia-Ukraina` | angka bulat | 2.465 | 368 | 0 | 1369 | 0 · 1 · 4 |
| `korban_Israel-Gaza-Lebanon` | angka bulat | 2.465 | 225 | 0 | 1636 | 0 · 3 · 2 |
| `korban_Iran` | angka bulat | 2.465 | 62 | 0 | 7830 | 0 · 176 · 1 |
| `korban_Yaman` | angka bulat | 2.465 | 165 | 0 | 372 | 10 · 2 · 5 |
| `korban_Suriah` | angka bulat | 2.465 | 91 | 0 | 1369 | 18 · 37 · 3 |
| `korban_Sudan` | angka bulat | 2.465 | 181 | 0 | 10630 | 0 · 1 · 4 |
| `korban_Etiopia` | angka bulat | 2.465 | 256 | 0 | 3169 | 0 · 1 · 5 |
| `korban_Myanmar` | angka bulat | 2.465 | 53 | 0 | 173 | 0 · 1 · 5 |
| `korban_RD Kongo` | angka bulat | 2.465 | 84 | 0 | 843 | 2 · 15 · 11 |
| `korban_Sahel` | angka bulat | 2.465 | 134 | 0 | 400 | 0 · 1 · 15 |
| `korban_Lainnya` | angka bulat | 2.465 | 321 | 18 | 592 | 178 · 173 · 131 |
| `korban_total` | angka bulat | 2.465 | 853 | 76 | 11069 | 208 · 230 · 166 |
| `kejadian_total` | angka bulat | 2.465 | 105 | 17 | 148 | 45 · 41 · 33 |
| `status` | kategori | 2.465 | 2 |  |  | final · awal |

## `laporan_keuangan_pltr.csv`

25 baris · 2 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tanggal_rilis` | tanggal | 25 | 25 | 2020-11-12 | 2026-11-02 | 2020-11-12 · 2021-02-16 · 2021-05-11 |
| `kuartal` | teks | 25 | 25 |  |  | Q3 2020 · Q4 2020 · Q1 2021 |

## `peristiwa_perang.csv`

48 baris · 6 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tanggal` | tanggal | 48 | 48 | 2020-11-04 | 2026-09-01 | 2020-11-04 · 2020-11-10 · 2021-02-01 |
| `peristiwa` | teks | 48 | 48 |  |  | Perang Tigray dimulai · Gencatan senjata Nagorno-Karabakh · Kudeta militer Myanmar |
| `kategori` | kategori | 48 | 4 |  |  | eskalasi · deeskalasi · keterlibatan_as |
| `kawasan` | kategori | 48 | 5 |  |  | Timur Tengah · Eropa & Kaukasus · Asia |
| `keterangan` | teks | 48 | 48 |  |  | Pemerintah Etiopia melancarkan operasi… · Armenia dan Azerbaijan menandatangani g… · Militer Myanmar mengambil alih kekuasaa… |
| `sumber` | teks | 48 | 45 |  |  | https://en.wikipedia.org/wiki/Tigray_war · https://en.wikipedia.org/wiki/2020_Nago… · https://en.wikipedia.org/wiki/2021_Myan… |
