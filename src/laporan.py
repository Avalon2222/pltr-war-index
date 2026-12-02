"""Laporan dan pemeriksaan kualitas data harga, konflik, dan peristiwa.

Fungsi murni (tanpa Streamlit) supaya mudah diuji: memeriksa kesehatan ketiga tabel, menyusun laporan Markdown
dari kinerja saham dan peristiwa, dan membuat teks ringkas yang siap dibagikan.
"""
from __future__ import annotations

import pandas as pd

from src import intensitas
from src.ambil_harga import TICKER


def cek_kualitas(harga: pd.DataFrame, konflik: pd.DataFrame, peristiwa: pd.DataFrame) -> pd.DataFrame:
    """Pemeriksaan kualitas harga, konflik harian, dan peristiwa: kolom pemeriksaan, nilai, status ("ok" / "perhatian")."""
    baris: list[tuple[str, str, str]] = []

    def catat(nama: str, nilai: int | float | str, bermasalah: bool) -> None:
        baris.append((nama, str(nilai), "perhatian" if bermasalah else "ok"))

    catat("Baris harga", len(harga), len(harga) == 0)
    if not harga.empty:
        dobel = int(harga.duplicated(subset=["tanggal", "ticker"]).sum())
        catat("Pasangan tanggal-ticker ganda", dobel, dobel > 0)
        close = pd.to_numeric(harga["close"], errors="coerce")
        close_aneh = int((close.isna() | (close <= 0)).sum())
        catat("Harga close kosong atau ≤ 0", close_aneh, close_aneh > 0)
        ticker_asing = int((~harga["ticker"].isin(TICKER)).sum())
        catat("Ticker di luar daftar", ticker_asing, ticker_asing > 0)
        hari = harga.groupby("ticker")["tanggal"].nunique()
        catat("Ticker dengan < 60 hari data", int((hari < 60).sum()), bool((hari < 60).any()))

    catat("Hari konflik", len(konflik), len(konflik) == 0)
    if not konflik.empty:
        tgl = pd.to_datetime(konflik["tanggal"], errors="coerce")
        catat("Tanggal konflik ganda", int(tgl.duplicated().sum()), bool(tgl.duplicated().any()))
        kolom_korban = [k for k in konflik.columns if k.startswith("korban_") and k != "korban_total"]
        angka = konflik[kolom_korban].apply(pd.to_numeric, errors="coerce")
        negatif = int((angka < 0).sum().sum())
        catat("Korban negatif", negatif, negatif > 0)
        if "korban_total" in konflik.columns and kolom_korban:
            total = pd.to_numeric(konflik["korban_total"], errors="coerce")
            selisih = int(((angka.fillna(0).sum(axis=1) - total).abs() > 0.5).sum())
            catat("Total korban tidak sama dengan jumlah teater", selisih, selisih > 0)
        jeda = tgl.sort_values().diff().dt.days
        bolong = int((jeda > 1).sum())
        catat("Hari yang terlewat di deret konflik", bolong, bolong > 0)

    catat("Peristiwa perang", len(peristiwa), len(peristiwa) == 0)
    if not peristiwa.empty:
        tgl_p = pd.to_datetime(peristiwa["tanggal"], errors="coerce")
        catat("Tanggal peristiwa kosong", int(tgl_p.isna().sum()), bool(tgl_p.isna().any()))
        if not harga.empty:
            tgl_h = pd.to_datetime(harga["tanggal"], errors="coerce")
            luar = int(((tgl_p < tgl_h.min()) | (tgl_p > tgl_h.max())).sum())
            catat("Peristiwa di luar rentang harga", luar, luar > 0)
        tanpa_sumber = int(peristiwa["sumber"].fillna("").astype(str).str.strip().eq("").sum())
        catat("Peristiwa tanpa sumber", tanpa_sumber, tanpa_sumber > 0)
        kategori_kosong = int(peristiwa["kategori"].fillna("").astype(str).str.strip().eq("").sum())
        catat("Peristiwa tanpa kategori", kategori_kosong, kategori_kosong > 0)

    return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])
