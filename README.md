# 🛰️ PLTR War Index

[![tests](https://github.com/Avalon2222/pltr-war-index/actions/workflows/tests.yml/badge.svg)](https://github.com/Avalon2222/pltr-war-index/actions/workflows/tests.yml) [![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://pltr-war-index.streamlit.app)

> **Does war pay?** Saham Palantir (PLTR) diuji dengan **event study** terhadap 48 peristiwa perang, eskalasi,
> serangan AS, dan gencatan senjata sejak IPO 2020, lalu disandingkan dengan korban konflik harian dari **UCDP**.
> Apakah PLTR benar-benar "saham perang", atau pasar hanya melihatnya sebagai saham AI? Dibangun dengan Python,
> pandas, NumPy, Plotly, dan Streamlit.

## 🇬🇧 In English

**Every war has a ticker. Is Palantir's one of them?** A finance-grade event study of Palantir stock around 48
hand-curated war events (invasions, escalations, US strikes, ceasefires) from its 2020 IPO to 2026, using a market
model, abnormal returns, t-tests, and a 1,000-draw placebo test against random dates. Then a weekly cross-check
against UCDP conflict deaths, and a head-to-head with Lockheed Martin, Northrop, RTX, and the defense ETF.

- **Pick** any event (Russia invades Ukraine, the 2026 Iran war, the Gaza ceasefire) and see PLTR's cumulative abnormal return next to ITA, LMT, and QQQ.
- **Average** every war by category, with 95% confidence bands, and see whether it beats random days.
- **Flag** events that collide with Palantir earnings, the biggest confounder in the data.
- **Correlate** weekly conflict deaths with PLTR's excess return across ±4 week lags.

**Built with:** Python, pandas, NumPy, Plotly, Streamlit  
**Data:** Yahoo Finance daily prices (8 tickers), UCDP GED 26.1 + Candidate 2026 conflict deaths, a curated event list with a source link for every row  
**Engineering:** Pure, tested event-study module (25 pytest tests), weekly GitHub Actions data refresh, live price fetch with snapshot fallback, learning mode

*The rest of this README is in Indonesian.*

**🚀 Coba langsung di browser:** [pltr-war-index.streamlit.app](https://pltr-war-index.streamlit.app)

![Grafik utama](docs/screenshots/01_grafik.png)

> ℹ️ **Disclaimer.** Ini proyek analisis data untuk edukasi, **bukan saran investasi**, dan tidak berafiliasi dengan
> Palantir Technologies. Daftar peristiwa dikurasi manual; setiap baris punya tautan sumber yang bisa diperiksa.

## Latar belakang

Palantir lahir dari dunia intelijen: salah satu investor awalnya In-Q-Tel, lengan investasi CIA. Perangkat lunaknya
dipakai militer AS, NATO, dan Ukraina, dan CEO-nya sering menyebut misi perusahaan adalah membantu Barat unggul,
termasuk di medan perang. Setiap
kali konflik besar pecah, linimasa ramai dengan klaim yang sama: *"PLTR pasti terbang."* Klaim itu jarang dicek balik.

Proyek ini mengujinya dengan cara yang dipakai di jurnal keuangan: **event study**. Untuk setiap peristiwa, kita hitung
berapa return PLTR yang "seharusnya" terjadi berdasarkan gerakan pasar, lalu ukur selisihnya. Kalau perang memang
menguntungkan Palantir, selisih itu (abnormal return) harus positif dan lebih besar daripada hari-hari biasa.

## Apa yang terlihat dari data

Dengan pengaturan default (jendela hari −1 s/d +10, patokan S&P 500):

| Temuan | Angka |
|---|---|
| Rata-rata CAR PLTR di 45 peristiwa yang datanya cukup | **+1,0%**, tidak berbeda dari tanggal acak (p plasebo = 0,67) |
| Perang baru pecah + eskalasi (30 peristiwa) | rata-rata **+4,0%**, 67% naik (p plasebo ≈ 0,12, belum signifikan) |
| Gencatan senjata / damai (9 peristiwa) | rata-rata **−3,8%**, hanya 33% naik |
| Rusia menginvasi Ukraina (24 Feb 2022) | **+22,1%**, p = 0,013 |
| AS dan Israel memulai perang dengan Iran (28 Feb 2026) | **+22,5%**, p = 0,014 |
| Tanpa peristiwa yang bertabrakan dengan laporan keuangan (35 peristiwa) | rata-rata turun menjadi **−1,0%** |
| Korelasi return harian PLTR sejak IPO | QQQ **0,51**, ETF pertahanan ITA **0,33**, Lockheed Martin **0,02** |
| Kinerja sejak IPO (termasuk dividen) | PLTR **18,1x**, ITA 2,8x, QQQ 2,6x, S&P 500 2,5x, LMT 1,8x |

Ringkasnya: **pasar memperlakukan Palantir sebagai saham software/AI, bukan kontraktor senjata.** Rata-rata perang
tidak membuatnya bergerak aneh. Tapi dua perang terbesar dalam data (invasi Ukraina 2022 dan perang Iran 2026) memang
diikuti lonjakan lebih dari 20% di atas pasar, dan pola "naik saat perang, turun saat damai" terlihat walau belum cukup
kuat untuk disebut bukti. Beberapa lonjakan yang paling besar (Tower 22 Januari 2024, serangan Israel ke Iran Oktober
2024) ternyata bertepatan dengan laporan keuangan PLTR, yang sering membuat sahamnya naik 20-30% dalam sehari.

## 🚀 Mulai dari sini

**Apakah saham Palantir bergerak berbeda saat perang pecah?** Buka aplikasinya, lalu coba tiga langkah ini:

1. **📈 War chart**: Lihat harga saham PLTR bersama tanggal pecahnya perang.
2. **🎯 Single event**: Pilih satu peristiwa untuk melihat gerakan saham yang tidak dijelaskan oleh gerakan pasar.
3. **📊 All wars**: Cek hasil event study untuk semua perang beserta uji plasebonya.

Langkah yang sama juga tampil di aplikasi, di expander **🚀 Mulai dari sini** di atas deretan tab.

## Fitur

| Tab | Isi |
|---|---|
| 📈 War chart | Harga PLTR (skala log) dengan titik setiap peristiwa berwarna menurut jenisnya, pembanding yang dinormalisasi, dan batang korban konflik mingguan per teater (Rusia-Ukraina, Israel-Gaza-Lebanon, Iran, Sudan, ...) |
| 🎯 Single event | Pilih satu peristiwa: CAR PLTR vs ITA, LMT, QQQ, abnormal return harian, t-stat, p-value, beta, peringatan bila laporan keuangan jatuh di jendela, tabel harian dan rumus market model |
| 📊 All wars | Rata-rata CAR per jenis peristiwa dengan pita kepercayaan 95%, CAR setiap peristiwa (yang signifikan diberi garis tepi), **uji plasebo** 1.000 kumpulan tanggal acak, unduh hasil |
| 🔥 War intensity | Korban mingguan UCDP vs harga, korelasi lonjakan korban dengan return lebih pada lag −4 s/d +4 minggu, minggu 10% "terpanas" vs lainnya, scatter per minggu |
| 🛡️ Defense or tech? | Kinerja relatif 8 ticker, matriks korelasi, korelasi bergulir 120 hari PLTR dengan ITA, LMT, dan QQQ |
| 🗂️ Data & sources | Daftar 48 peristiwa dengan tautan sumber, unduh semua CSV, tabel sumber data |
| ⚙️ How it works | Alur analisis langkah demi langkah dan keterbatasannya |
| 🎓 Mode belajar | Toggle di sidebar: setiap tab menampilkan penjelasan istilah |

Sidebar mengatur saham yang diuji (bisa diganti ke LMT atau ITA untuk perbandingan), patokan pasar (SPY, QQQ, ITA, atau
tanpa patokan), panjang jendela, jenis peristiwa, dan opsi membuang peristiwa yang bertabrakan dengan laporan keuangan.

![Satu peristiwa](docs/screenshots/02_satu_peristiwa.png)
![Semua perang](docs/screenshots/03_semua_perang.png)
![Uji plasebo](docs/screenshots/04_plasebo.png)
![Intensitas perang](docs/screenshots/05_intensitas.png)
![Pertahanan atau teknologi](docs/screenshots/06_pertahanan_vs_tech.png)

## Cara menjalankan

```bash
git clone https://github.com/Avalon2222/pltr-war-index.git
cd pltr-war-index
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Jalankan pengujian dengan `python -m pytest tests/ -v` (25 tes, tanpa internet).
Aplikasi mengambil harga terbaru dari Yahoo Finance bila terjangkau, dan memakai snapshot di `data/` bila tidak.

### Memperbarui data

```bash
python -m src.ambil_harga        # harga 8 ticker sejak 30 Sep 2020 (beberapa detik)
python -m src.siapkan_konflik    # unduh UCDP GED (39 MB zip) + Candidate terbaru, ringkas jadi korban harian
```

GitHub Actions (`.github/workflows/perbarui-data.yml`) menjalankan keduanya tiap Senin dan melakukan commit bila ada
perubahan. Peristiwa baru ditambahkan manual ke `data/peristiwa_perang.csv` (format di [data/SUMBER_DATA.md](data/SUMBER_DATA.md)).

## Cara kerja (ringkas)

```mermaid
flowchart LR
    Y[Yahoo Finance<br/>8 ticker harian] --> R[Return harian<br/>adjusted close]
    P[peristiwa_perang.csv<br/>48 peristiwa + sumber] --> E
    R --> E[Event study<br/>market model 120 hari]
    E --> A[AR, CAR, t-stat]
    R --> PL[Uji plasebo<br/>1.000 x tanggal acak]
    A --> APP[Streamlit app]
    PL --> APP
    U[UCDP GED + Candidate<br/>~150 ribu kejadian] --> K[Korban harian<br/>per teater]
    K --> I[Korelasi mingguan<br/>lag -4..+4]
    I --> APP
    L[Tanggal laporan<br/>keuangan PLTR] --> E
```

1. **Hari 0** = hari bursa pertama pada atau setelah tanggal peristiwa (perang yang pecah hari Sabtu baru direspons Senin).
2. **Market model.** Regresi `R_PLTR = α + β × R_SPY` pada hari −130 s/d −11 sebelum peristiwa.
3. **Abnormal return** = return asli − (α + β × return pasar). Dijumlah menjadi **CAR** di jendela peristiwa.
4. **Uji t** per peristiwa: `t = CAR / (σ × √L)`. **Uji plasebo**: rata-rata CAR dari 1.000 kumpulan hari bursa acak.
5. **Intensitas.** Korban UCDP dijumlah per minggu, diubah ke perubahan log, dikorelasikan dengan return PLTR dikurangi pasar.

Penjelasan lengkap dengan contoh angka ada di [docs/BELAJAR.md](docs/BELAJAR.md).

## Data

| File | Isi | Sumber |
|---|---|---|
| `data/harga_saham.csv` | Harga harian PLTR, SPY, QQQ, ITA, LMT, NOC, RTX, GD sejak 30 Sep 2020 (close, adjusted close, volume) | [Yahoo Finance](https://finance.yahoo.com/quote/PLTR/) |
| `data/peristiwa_perang.csv` | 48 peristiwa 2020-2026: tanggal, jenis, kawasan, keterangan, tautan sumber | Kurasi manual (Wikipedia, CFR, media) |
| `data/konflik_harian.csv` | Korban harian kekerasan bersenjata per teater konflik, 2020 s/d Sep 2026 | [UCDP GED 26.1 + Candidate](https://ucdp.uu.se/downloads/) |
| `data/laporan_keuangan_pltr.csv` | 25 tanggal rilis laporan kuartalan PLTR | Kalender rilis publik, dicek dengan lonjakan volume |

Detail kolom, cara pembaruan, dan lisensi tiap sumber ada di [data/SUMBER_DATA.md](data/SUMBER_DATA.md).

## Keterbatasan

- **Pemilihan peristiwa itu subjektif.** 48 peristiwa ini dipilih karena besar dan ramai diberitakan. Daftar lain bisa
  memberi hasil lain; silakan tambah baris di CSV dan lihat apakah kesimpulannya berubah.
- **Peristiwa bertumpuk.** Serangan AS ke Iran (22 Juni 2025) dan gencatan senjata dua hari kemudian berada di jendela
  yang sama. Efeknya tidak bisa dipisahkan.
- **Pasar bisa tahu duluan.** Invasi Ukraina sudah diperingatkan berminggu-minggu. Geser jendela ke −10 untuk melihatnya.
- **PLTR sangat bergejolak.** Dengan simpangan baku harian sekitar 4%, hanya gerakan yang sangat besar yang bisa
  dibedakan dari kebetulan. Itulah alasan uji plasebo dipakai.
- **UCDP 2026 masih rilis awal** (Candidate) dan biasanya direvisi naik. GDELT dan ACLED tidak dipakai: GDELT DOC API
  membatasi permintaan dengan ketat, ACLED butuh akun.

## Struktur repositori

```
pltr-war-index/
├── app.py                       # UI Streamlit (7 tab + mode belajar)
├── src/
│   ├── studi_peristiwa.py       # event study: market model, AR/CAR, t-test, plasebo (murni, tanpa Streamlit)
│   ├── intensitas.py            # korban mingguan, korelasi lag, korelasi bergulir, kinerja relatif
│   ├── ambil_harga.py           # unduh harga dari Yahoo Finance
│   ├── siapkan_konflik.py       # unduh + ringkas UCDP GED/Candidate
│   └── muat_data.py             # baca CSV, harga live dengan cadangan snapshot
├── data/                        # snapshot CSV + SUMBER_DATA.md
├── tests/                       # 25 tes pytest
├── docs/
│   ├── BELAJAR.md               # panduan konsep dan kode
│   ├── LATIHAN.md               # latihan bertingkat
│   └── screenshots/
└── .github/workflows/           # tes + pembaruan data mingguan
```

## Belajar dari proyek ini

- [docs/BELAJAR.md](docs/BELAJAR.md): event study dari nol, market model, abnormal return, uji t, uji plasebo, dan
  cara membaca korelasi lag. Setiap konsep disertai potongan kode dari `src/`.
- [docs/LATIHAN.md](docs/LATIHAN.md): 8 latihan dari menambah peristiwa sampai membuat model Fama-French sederhana.

## Rencana pengembangan

- Tambah lapisan berita kontrak Palantir (Army, Maven, NHS, Ukraina) dari USAspending sebagai peristiwa pembanding.
- Model tiga faktor (pasar, teknologi, pertahanan) sebagai pengganti market model satu faktor.
- Data peristiwa harian ACLED untuk teater tertentu bila akses tersedia.
- Uji intraday untuk peristiwa yang terjadi saat bursa buka.

## 📒 Kamus data

Setiap kolom di berkas CSV dan JSON folder `data/` dirangkum otomatis: jenis (angka bulat, angka desimal, tanggal,
boolean, kategori, atau teks), jumlah baris terisi, nilai unik, nilai terkecil dan terbesar, serta beberapa contoh.
Bagian **📒 Kamus data** di tab penjelasan menampilkannya per berkas dan bisa diunduh sebagai Markdown; salinan
yang sudah dibuat tersimpan di [`docs/KAMUS_DATA.md`](docs/KAMUS_DATA.md). Jenisnya ditebak dari isinya, jadi
kolom berisi `ya/tidak` tercatat sebagai boolean dan kolom tanggal berformat ISO 8601 tercatat sebagai tanggal.

Setelah data berubah, perbarui kamusnya:

```bash
python -m src.kamus_data          # tulis ulang docs/KAMUS_DATA.md
python -m src.kamus_data --cek    # pastikan berkas dan kolomnya masih sama (keluar 1 kalau beda)
```

## 🔗 Korelasi dua kolom

Di tab penjelasan ada ekspander **🔗 Korelasi dua kolom**. Pilih satu berkas data lalu satu pasangan kolom angka;
hasilnya diagram pencar dengan garis tren dan dua ukuran sekaligus. **Pearson** mengukur hubungan garis lurus dan mudah
tertarik satu nilai ekstrem, **Spearman** memakai peringkat sehingga lebih tahan. Kalau keduanya jauh berbeda, ringkasannya
mengingatkan untuk melihat grafiknya dulu. Semua pasangan di berkas itu diurutkan dari yang paling erat dan bisa diunduh
sebagai CSV.

Dari terminal:

```bash
python -m src.korelasi                                  # berkas dan kolom contoh
python -m src.korelasi data/konflik_harian.csv   # semua pasangan kolom angka
python -m src.korelasi data/konflik_harian.csv korban_Rusia-Ukraina korban_Sudan
```

Semua logikanya murni di `src/korelasi.py` dan diuji di `tests/test_korelasi.py`. Hanya baris yang kedua kolomnya terisi
yang dihitung, dan jumlah baris yang dilewati selalu disebut. Korelasi tidak membuktikan sebab-akibat: dua kolom bisa
searah hanya karena sama-sama dipengaruhi hal lain, misalnya waktu atau ukuran.

## 📐 Sebaran & pencilan

Di tab penjelasan ada ekspander **📐 Sebaran & pencilan**. Pilih satu berkas data dan satu kolom angka; ringkasannya
memakai minimum, kuartil 1, median, kuartil 3, dan maksimum, yang tidak mudah tergeser satu nilai ekstrem seperti
rata-rata. Baris yang nilainya di bawah `Q1 - k × IQR` atau di atas `Q3 + k × IQR` (aturan Tukey, `k` = 1,5 untuk
pencilan umum atau 3 untuk pencilan ekstrem) ditandai sebagai pencilan, diurutkan dari yang paling jauh dari median,
dan bisa diunduh sebagai CSV untuk dicek satu per satu. Histogramnya menandai median dan kedua pagar.

Dari terminal:

```bash
python -m src.sebaran                                   # berkas dan kolom contoh
python -m src.sebaran data/harga_saham.csv volume   # kolom lain di berkas mana pun
python -m src.sebaran data/harga_saham.csv volume --pengali 3
```

Semua logikanya murni di `src/sebaran.py` dan diuji di `tests/test_sebaran.py`. Kuartil dihitung dengan interpolasi
linear seperti bawaan pandas, nilai yang tepat di pagar tidak dihitung sebagai pencilan, dan sel yang kosong atau bukan
angka tidak ikut dihitung tetapi jumlahnya selalu disebut di ringkasan. Pencilan bukan berarti salah: bisa salah ketik,
kejadian luar biasa, atau memang begitu datanya.

## 🧮 Tabel silang

Di tab penjelasan ada ekspander **🧮 Tabel silang**. Pilih satu berkas data lalu dua kolom kategori, satu untuk baris
dan satu untuk kolom; tiap sel berisi jumlah baris, total, atau rata-rata satu kolom angka untuk pasangan kategori itu.
Kolom tanggal ikut ditawarkan sebagai sumbu tahun. Paling banyak 6, 12, atau 25 kategori per sumbu yang dipertahankan;
sisanya dilipat menjadi satu baris atau kolom "lainnya" supaya jumlah di tepi tabel tetap utuh. Angkanya bisa dibaca
sebagai persen dari total, per baris, atau per kolom, digambar sebagai peta panas, dan diunduh sebagai CSV.

Dari terminal:

```bash
python -m src.tabel_silang                      # berkas contoh dengan pasangan kolom contoh
python -m src.tabel_silang data/peristiwa_perang.csv kawasan kategori  # jumlah baris per pasangan kategori
python -m src.tabel_silang data/peristiwa_perang.csv kawasan kategori --persen baris
```

Semua logikanya murni di `src/tabel_silang.py` dan diuji di `tests/test_tabel_silang.py`. Sumbu kategori memakai
aturan yang sama dengan 🏆 Klasemen, ditambah kolom angka bulat dengan sedikit nilai berbeda (tahun, kuartal). Sumbu
angka diurutkan menaik dan yang dilipat adalah nilai-nilai paling awal; sumbu lain diurutkan dari jumlah terbesar.
Baris yang salah satu kategorinya kosong tidak dihitung, tetapi jumlahnya selalu disebut di ringkasan.

## 🎛️ Saring tabel per kolom

Di tab penjelasan ada ekspander **🎛️ Saring tabel per kolom**. Pilih satu berkas data lalu kolom yang ingin disaring:
kolom angka disaring dengan penggeser rentang, kolom kategori dengan daftar nilai, dan kolom teks dengan potongan kata.
Semua syarat berlaku sekaligus, jumlah baris yang lolos selalu dilaporkan (juga kalau nol), dan hasilnya bisa diunduh
sebagai CSV lengkap walau layar hanya menampilkan 200 baris pertama.

Dari terminal, syarat ditulis sebagai teks pendek: `kolom=a..b` (rentang angka), `kolom=a|b` (salah satu nilai), dan
`kolom~kata` (mengandung potongan teks):

```bash
python -m src.penyaring                            # berkas contoh dengan syarat contoh
python -m src.penyaring data/peristiwa_perang.csv  # tanpa syarat: jenis dan isi tiap kolom
python -m src.penyaring data/peristiwa_perang.csv "kategori=eskalasi" "kawasan=Timur Tengah"
```

Semua logikanya murni di `src/penyaring.py` dan diuji di `tests/test_penyaring.py`. Jenis kolom dikenali dari isinya
(angka kalau 80 % selnya terbaca sebagai angka, kategori kalau nilai berbedanya 30 atau kurang, selebihnya teks), sel
kosong tidak pernah lolos syarat, dan pencocokan teks tidak peka huruf besar maupun aksen, sama seperti pencarian
global.

## ⚖️ Konsentrasi

Di tab penjelasan ada ekspander **⚖️ Konsentrasi**. Klasemen menunjukkan siapa yang terbesar, bagian ini menjawab
seberapa besar kendalinya: berapa kategori yang cukup untuk mencapai 80 % dari total (targetnya bisa diganti 50 atau 90 %),
lengkap dengan diagram Pareto dan unduh CSV. Sebarannya dirangkum dengan indeks Herfindahl-Hirschman (HHI), yaitu jumlah
kuadrat pangsa, dari mendekati 0 (tersebar) sampai 10.000 (semuanya milik satu kategori).

Dari terminal:

```bash
python -m src.konsentrasi                                # berkas dan ukuran bawaan
python -m src.konsentrasi data/peristiwa_perang.csv kawasan   # menurut jumlah baris
python -m src.konsentrasi data/peristiwa_perang.csv --target 50
```

Semua logikanya murni di `src/konsentrasi.py` dan diuji di `tests/test_konsentrasi.py`. Sebutan "tersebar" (di bawah
1.000), "cukup terpusat", dan "terpusat" (1.800 ke atas) mengikuti patokan pedoman merger Amerika Serikat edisi 2023,
jadi untuk data selain pasar anggap sebagai gambaran kasar. Angkanya hanya menggambarkan isi berkas data di repo ini:
kategori yang tidak tercatat tentu tidak ikut terhitung.

## 🏆 Klasemen

Di tab penjelasan ada ekspander **🏆 Klasemen**. Pilih satu berkas data, kolom kategorinya (misalnya negara atau
provinsi), dan ukurannya: total, rata-rata, atau maksimum satu kolom angka, atau sekadar jumlah baris. Kategori lalu
diurutkan dari yang terbesar (atau terkecil) dalam grafik batang dan tabel, lengkap dengan pangsanya terhadap total;
kategori di luar daftar dilipat menjadi satu baris supaya totalnya tetap utuh.
Bawaannya `kategori` menurut jumlah baris pada `peristiwa_perang.csv`, sepuluh teratas.

Dari terminal:

```bash
python -m src.klasemen                       # berkas contoh, kategori dan ukuran bawaan, 10 teratas
python -m src.klasemen data/peristiwa_perang.csv kategori "jumlah baris" - 5 terbawah
```

Semua logikanya murni di `src/klasemen.py` dan diuji di `tests/test_klasemen.py`. Kolom kategori dikenali dari isinya
(teks dengan 2–500 nilai berbeda; tautan, pengenal, dan keterangan panjang dilewati), peringkat memakai aturan
kompetisi (nilai sama berbagi posisi dan posisi berikutnya dilompati), dan baris tanpa kategori dihitung lalu
dilaporkan, bukan dibuang diam-diam.

## 📈 Tren per periode

Di tab penjelasan ada ekspander **📈 Tren per periode**. Membandingkan dua periode bisa menyesatkan kalau salah satunya
kebetulan ekstrem, jadi bagian ini menampilkan seluruh perjalanannya: total, rata-rata, atau jumlah baris untuk setiap
tahun, bulan, minggu, hari, atau jam, lengkap dengan rata-rata bergerak dan unduh CSV. Datanya bisa dipersempit ke satu
kelompok saja. Bawaannya total `korban_Rusia-Ukraina` per tahun pada `konflik_harian.csv`.

Dari terminal:

```bash
python -m src.tren_periode                     # berkas dan ukuran bawaan
python -m src.tren_periode data/konflik_harian.csv tanggal --ukuran "jumlah baris" --jendela 5
python -m src.tren_periode data/konflik_harian.csv --hanya "status=final"
```

Semua logikanya murni di `src/tren_periode.py` dan diuji di `tests/test_tren_periode.py`. Periode tanpa baris tetap
ditampilkan: nilainya 0 untuk total dan jumlah baris, kosong untuk rata-rata. Kalau data periode terakhir belum sampai
ujung periodenya, periode itu digambar pucat dan tidak ikut dibandingkan, supaya tahun yang baru berjalan tidak terbaca
sebagai penurunan. Untuk kolom yang hanya berisi tahun, penuh tidaknya tahun terakhir tidak bisa diketahui dari datanya.

## 📆 Bandingkan dua periode

Di tab penjelasan ada ekspander **📆 Bandingkan dua periode**. Pilih satu berkas data, kolom waktunya, dan satuan
periode (tahun, bulan, minggu, hari, atau jam), lalu dua periode ditampilkan berdampingan: jumlah baris serta total
dan rata-rata tiap kolom angka, dengan selisih dan persentase perubahannya. Bawaannya dua periode terakhir yang ada
datanya, misalnya `2025` dan `2026` pada `konflik_harian.csv`.

Dari terminal:

```bash
python -m src.dua_periode                      # berkas contoh, dua periode terakhir
python -m src.dua_periode data/konflik_harian.csv tanggal tahun 2025 2026
```

Semua logikanya murni di `src/dua_periode.py` dan diuji di `tests/test_dua_periode.py`. Kolom waktu dikenali dari
isinya (tanggal ISO, tahun, atau stempel waktu Unix), kolom pengenal seperti id, kode, IMO, dan MMSI serta koordinat
sengaja tidak dijumlahkan, dan periode yang kosong tidak ditawarkan supaya perbandingannya selalu punya isi.

## 🔍 Cari di semua data

Pertanyaan yang paling sering muncul saat membuka folder `data/` adalah "kata ini ada di berkas mana?". Bagian
**🔍 Cari di semua data** di tab penjelasan menjawabnya dengan satu kotak: ketik kata atau angka (minimal 2
karakter), lalu semua berkas CSV dan JSON di `data/` diperiksa sekaligus tanpa peka huruf besar maupun aksen.
Hasilnya berupa tabel berkas yang cocok (jumlah baris cocok, total baris, kolom tempat kata itu muncul) dan
beberapa contoh baris dengan kata kuncinya ditebalkan.

Logikanya ada di `src/pencarian.py` dan bisa dipakai langsung dari Python:

```python
from src import pencarian

for cocokan in pencarian.cari_di_data("China"):
    print(cocokan.berkas, cocokan.baris_cocok, cocokan.nama_kolom)
```

## 🔄 Apa yang berubah sejak cuplikan terakhir

Berkas di `data/` bisa berubah tanpa terasa, apalagi yang diperbarui otomatis. `data/cuplikan_data.json`
menyimpan cuplikan setiap berkas data pada satu titik waktu: jumlah baris, daftar kolom, ukuran, dan sidik
SHA-256 isinya. Bagian **🔄 Apa yang berubah sejak cuplikan terakhir** di tab penjelasan membandingkan data
yang sedang dipakai aplikasi dengan cuplikan itu, lalu menandai berkas yang baru, hilang, bertambah atau
berkurang baris, dan kolom yang berubah.

Setelah data baru diperiksa, perbarui cuplikannya:

```bash
python -m src.cuplikan          # tulis cuplikan baru
python -m src.cuplikan --cek    # hanya tampilkan perbedaan (keluar 1 kalau ada yang berubah)
```

## 🧩 Gabung dua berkas

Data di folder `data/` terpecah ke beberapa berkas yang saling merujuk lewat kode. Bagian **🧩 Gabung dua berkas**
menambahkan kolom dari satu berkas ke berkas lain. Contoh bawaannya menaruh jumlah korban konflik di sebelah harga
penutupan saham pada tanggal yang sama. Pasangan kolom yang cocok dicari dari isinya, dan hasilnya bisa diunduh
sebagai CSV.

Dari terminal:

```bash
python -m src.gabung_berkas data/harga_saham.csv data/konflik_harian.csv
python -m src.gabung_berkas data/harga_saham.csv data/konflik_harian.csv --kunci tanggal=tanggal --irisan --keluar gabungan.csv
```

Perintah pertama hanya menampilkan ringkasannya:

```text
harga_saham.csv + konflik_harian.csv lewat tanggal = tanggal
12.056 dari 12.536 baris mendapat pasangan (96,2 %). Kunci yang tidak ditemukan: 2026-10-01, 2026-10-02, 2026-10-05, dan 57 lainnya.
```

Ringkasannya selalu menyebutkan baris yang tidak mendapat pasangan dan baris yang berlipat karena kuncinya berulang,
dua hal yang mudah terlewat saat menggabungkan di spreadsheet. Kunci kosong tidak pernah dianggap cocok. Logikanya ada
di `src/gabung_berkas.py` dan diuji di `tests/test_gabung_berkas.py`.

## 🖨️ Halaman cetak

Mencetak aplikasinya langsung dari peramban ikut membawa menu dan tombol. Bagian **🖨️ Halaman cetak** menyusun satu
berkas data menjadi halaman A4 yang bersih: ringkasan setiap kolom, tabel dengan judul kolom yang berulang di setiap
lembar, dan sumber datanya. Kolom dan jumlah barisnya bisa dipilih, dan kertasnya otomatis mendatar untuk tabel lebar.
Unduh berkas `.html`-nya, buka di peramban, lalu cetak atau simpan sebagai PDF.

Dari terminal:

```bash
python -m src.halaman_cetak data/konflik_harian.csv
python -m src.halaman_cetak data/konflik_harian.csv --kolom "tanggal,korban_Rusia-Ukraina,korban_Israel-Gaza-Lebanon" --baris 50 --keluar cetak.html
```

Kalau hanya sebagian baris atau kolom yang dicetak, halamannya menyebutkan berapa dari keseluruhannya. Logikanya ada di
`src/halaman_cetak.py` dan diuji di `tests/test_halaman_cetak.py`.

## 📗 Ekspor ke Excel

Lebih nyaman mengolah angka di spreadsheet? Bagian **📗 Ekspor ke Excel** di aplikasi menyediakan satu buku kerja
`.xlsx` berisi semua berkas tabel di `data/`: lembar **Daftar isi** di depan (nama lembar, berkas asal, jumlah baris
dan kolom, lengkap dengan tautan ke tiap lembar), lalu satu lembar per berkas dengan baris judul yang dibekukan dan
lebar kolom yang disesuaikan. Isi JSON bersarang ditulis sebagai teks, dan tabel yang melebihi batas baris Excel
dipotong dengan catatan di daftar isi. Isi yang sama selalu menghasilkan berkas yang sama persis.

Buku kerja yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.ekspor_excel                       # tulis pltr-war-index-semua-tabel.xlsx
python -m src.ekspor_excel --cek pltr-war-index-semua-tabel.xlsx   # cocokkan isi lembar dengan data/ saat ini
```

## 📦 Paket data lengkap

Ingin mengolah ulang angkanya sendiri? Bagian **📦 Paket data lengkap** di aplikasi menyediakan satu ZIP berisi
semua berkas di `data/`, ditambah `docs/KAMUS_DATA.md`, `data/SUMBER_DATA.md`, `CITATION.cff`, dan `LICENSE`.
Di dalamnya ada `BACA_DULU.txt` dan `MANIFEST.csv` yang mencatat jumlah baris, ukuran, dan sidik SHA-256 setiap
berkas. Isi yang sama selalu menghasilkan ZIP yang sama persis, jadi dua unduhan mudah dibandingkan.

Paket yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.paket_data                     # tulis pltr-war-index-paket-data.zip
python -m src.paket_data --cek pltr-war-index-paket-data.zip   # cocokkan isi ZIP dengan MANIFEST.csv
```

## 📚 Cara mengutip

Kalau angka, grafik, atau kode dari proyek ini kamu pakai di tulisan, presentasi, atau laporan, kutip seperti ini (gaya APA):

> Avalon2222. (2026). PLTR War Index [Perangkat lunak]. GitHub. https://github.com/Avalon2222/pltr-war-index. Aplikasi web: https://pltr-war-index.streamlit.app.

Versi BibTeX, kutipan untuk setiap sumber data, dan tombol unduh `.bib` ada di aplikasi, bagian **📚 Cara mengutip** (satu tempat dengan glosarium). GitHub juga membaca [`CITATION.cff`](CITATION.cff), jadi tombol **Cite this repository** di sidebar repo langsung memberi format APA dan BibTeX.

Yang paling penting tetap sumber aslinya. Sebutkan juga:

- [Yahoo Finance: harga harian PLTR, SPY, QQQ, ITA, LMT, NOC, RTX, GD](https://finance.yahoo.com/quote/PLTR/), Yahoo Finance
- [UCDP Georeferenced Event Dataset (GED) Global version 26.1](https://ucdp.uu.se/downloads/), Uppsala Conflict Data Program. Lisensi: CC BY 4.0
- [UCDP Candidate Events Dataset 2026](https://ucdp.uu.se/downloads/), Uppsala Conflict Data Program. Lisensi: CC BY 4.0
- [48 peristiwa perang dan gencatan senjata 2020-2026](https://github.com/Avalon2222/pltr-war-index/blob/main/data/SUMBER_DATA.md), Avalon2222. Lisensi: MIT

## 🔢 Format angka ringkas

Angka besar lebih enak dibaca dalam bentuk ringkas. Modul `src/angka_singkat.py` menyediakan helper kecil
yang bisa dipakai di mana saja:

| Fungsi | Contoh | Hasil |
|---|---|---|
| `singkat(nilai)` | `singkat(2_500_000)` | `2,5 jt` |
| `ribuan(nilai, desimal)` | `ribuan(1234.5, 2)` | `1.234,50` |
| `persen_dari(bagian, total)` | `persen_dari(25, 200)` | `12,5%` |
| `format_tabel(df)` | semua kolom angka | teks siap tampil |

Satuan yang dipakai: `rb` (ribu), `jt` (juta), `M` (miliar), `T` (triliun). Nilai kosong ditampilkan sebagai `–`.
Coba langsung dari terminal:

```bash
python -m src.angka_singkat 1234567
# 1,2 jt	1.234.567
```

## Lisensi

MIT untuk kode. Data mengikuti lisensi sumbernya: UCDP (CC BY 4.0), harga Yahoo Finance hanya untuk keperluan
non-komersial dan edukasi.
