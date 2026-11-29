"""
muat_data.py - Membaca semua CSV di folder data/ dengan tipe kolom yang benar.

Harga saham bisa diambil langsung dari Yahoo Finance (live). Kalau gagal (internet
mati, Yahoo berubah, kena limit), aplikasi otomatis memakai snapshot data/harga_saham.csv
yang diperbarui GitHub Actions setiap minggu.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src import ambil_harga

DIR_DATA = Path(__file__).resolve().parent.parent / "data"

KATEGORI = {
    "perang_baru": "Perang baru pecah",
    "eskalasi": "Eskalasi",
    "keterlibatan_as": "Serangan AS",
    "deeskalasi": "Gencatan senjata / damai",
}
URUTAN_KATEGORI = list(KATEGORI)


def muat_harga_snapshot(path: Path = DIR_DATA / "harga_saham.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    # Tanggal rusak membuat seluruh kolom tanggal tetap teks; harga teks ("n.a.") membuat kolom close
    # jadi teks dan pivot harga gagal. Tanggal rusak dibuang, harga rusak jadi NaN (hari tanpa harga).
    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")
    for kolom in ("close", "adj_close", "volume"):
        if kolom in df.columns:
            angka = pd.to_numeric(df[kolom], errors="coerce")
            # "inf" lolos to_numeric; return harian lalu jadi tak hingga dan CAR seluruh peristiwa rusak.
            df[kolom] = angka.where(np.isfinite(angka))
    df = df.dropna(subset=["tanggal"])
    # Baris dobel untuk tanggal dan ticker yang sama (snapshot lama tergabung unduhan baru) dulu
    # dirata-rata oleh pivot_table, jadi harganya bukan harga mana pun. Pakai baris terakhir.
    if "ticker" in df.columns:
        # "pltr" atau "PLTR " dari suntingan manual jadi kolom terpisah di tabel harga lebar.
        df["ticker"] = df["ticker"].map(lambda t: t.strip().upper() if isinstance(t, str) else t)
        # Baris tanpa ticker tidak bisa masuk tabel harga lebar; dulu jadi kolom "nan"/"" sendiri.
        df = df[df["ticker"].notna() & (df["ticker"] != "")]
        df = df.drop_duplicates(["tanggal", "ticker"], keep="last")
    if "volume" in df.columns:
        # Volume negatif bukan jumlah transaksi; sel seperti itu dianggap kosong.
        df["volume"] = df["volume"].where(df["volume"] >= 0)
    return df.reset_index(drop=True)


def muat_harga(live: bool = False) -> tuple[pd.DataFrame, str]:
    """Mengembalikan (harga, sumber). sumber = 'live' atau 'snapshot'."""
    if live:
        try:
            return ambil_harga.ambil_semua(jeda=0.2), "live"
        except Exception:  # noqa: BLE001 - apa pun errornya, jatuh ke snapshot
            pass
    return muat_harga_snapshot(), "snapshot"


def muat_peristiwa(path: Path = DIR_DATA / "peristiwa_perang.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    tanggal = pd.to_datetime(df["tanggal"], errors="coerce")
    if tanggal.isna().any():
        # Tanpa cek ini satu tanggal salah ketik (mis. 2023-13-01) membuat seluruh kolom jadi teks,
        # dan event study baru gagal jauh di belakang dengan pesan yang membingungkan.
        rusak = df.loc[tanggal.isna(), "peristiwa"].fillna("(tanpa nama)").tolist()
        raise ValueError(f"Tanggal peristiwa tidak valid di {Path(path).name}: {rusak}")
    df["tanggal"] = tanggal
    # Spasi di tepi nama peristiwa ikut tampil di grafik, dan peristiwa yang tersalin dua kali
    # (tanggal + nama sama) dulu dihitung dua kali di rata-rata CAR.
    df["peristiwa"] = df["peristiwa"].map(lambda p: " ".join(p.split()) if isinstance(p, str) else p)
    df = df.drop_duplicates(["tanggal", "peristiwa"], keep="first")
    # " Eskalasi" atau "ESKALASI" dari suntingan manual tetap dikenali.
    df["kategori"] = df["kategori"].str.strip().str.lower()
    asing = sorted(set(df["kategori"].dropna()) - set(KATEGORI))
    if asing or df["kategori"].isna().any():
        # Tanpa cek ini, salah ketik kategori diam-diam jadi label kosong di grafik.
        raise ValueError(f"Kategori peristiwa tidak dikenal di {Path(path).name}: {asing or ['(kosong)']}. "
                         f"Pilihan: {URUTAN_KATEGORI}")
    df["label_kategori"] = df["kategori"].map(KATEGORI)
    # " Eropa" atau "eropa" dari suntingan manual dulu jadi kawasan terpisah di grafik per kawasan.
    if "kawasan" in df.columns:
        df["kawasan"] = df["kawasan"].map(lambda k: " ".join(k.split()).capitalize() if isinstance(k, str) and k.strip() else "Lainnya")
    # Sort stabil: peristiwa di tanggal yang sama tetap urut seperti di CSV, sehingga nomor
    # urutnya (dipakai sebagai id di event study) tidak berubah tiap kali data dimuat.
    return df.sort_values("tanggal", kind="mergesort").reset_index(drop=True)


def muat_konflik(path: Path = DIR_DATA / "konflik_harian.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    # Satu tanggal rusak membuat parse_dates diam-diam menyerah (kolom tetap teks), lalu resample
    # mingguan gagal untuk seluruh tabel. Baris itu dibuang saja, sama seperti muat_laporan.
    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")
    # Satu sel korban bukan angka ("?") membuat kolomnya teks, dan resample().sum() lalu menyambung
    # teks, bukan menjumlah. Sel itu dihitung kosong (NaN), sehingga dilewati saat dijumlah.
    for kolom in df.columns:
        if kolom.startswith("korban_") or kolom == "kejadian_total":
            angka = pd.to_numeric(df[kolom], errors="coerce")
            # "inf" juga lolos to_numeric dan membuat total korban mingguan tak hingga.
            # Korban negatif juga tidak mungkin; nilai seperti -50 diam-diam mengurangi total minggu itu.
            df[kolom] = angka.where(np.isfinite(angka) & (angka >= 0))
    df = df.dropna(subset=["tanggal"])
    # Total yang kosong atau rusak ("?") sementara kolom teaternya terisi dulu membuat hari itu hilang
    # dari total mingguan; isi dari jumlah teater.
    teater = [k for k in df.columns if k.startswith("korban_") and k != "korban_total"]
    if "korban_total" in df.columns and teater:
        df["korban_total"] = df["korban_total"].fillna(df[teater].sum(axis=1, min_count=1))
    # Satu hari yang tercatat dua kali (gabungan unduhan lama dan baru) terhitung dua kali di total mingguan.
    df = df.drop_duplicates("tanggal", keep="last")
    return df.reset_index(drop=True)


def muat_laporan(path: Path = DIR_DATA / "laporan_keuangan_pltr.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    # Baris dengan tanggal rusak atau kosong dibuang; kalau tidak, kolomnya jadi teks dan
    # pengecekan "ada laporan keuangan di jendela?" gagal untuk semua peristiwa.
    df["tanggal_rilis"] = pd.to_datetime(df["tanggal_rilis"], errors="coerce")
    return df.dropna(subset=["tanggal_rilis"]).reset_index(drop=True)
