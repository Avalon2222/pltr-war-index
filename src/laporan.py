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


def laporan_markdown(harga_lebar: pd.DataFrame, peristiwa: pd.DataFrame, n_teratas: int = 5) -> str:
    """Laporan Markdown: kinerja relatif saham, drawdown terdalam, dan peristiwa per kategori dan kawasan."""
    baris = ["# PLTR War Index: saham Palantir dan perang", ""]
    if harga_lebar.empty:
        baris.append("_Tidak ada data harga._")
        return "\n".join(baris)
    awal, akhir = harga_lebar.index.min(), harga_lebar.index.max()
    baris.append(f"Rentang harga: {pd.Timestamp(awal):%d %b %Y} – {pd.Timestamp(akhir):%d %b %Y}; peristiwa perang yang diuji: **{len(peristiwa)}**.")
    relatif = intensitas.kinerja_relatif(harga_lebar).ffill().iloc[-1].sort_values(ascending=False)
    baris += ["", "## Kinerja sejak awal rentang (awal = 100)", "", "| Saham | Nilai akhir | Perubahan |", "|---|---|---|"]
    baris += [f"| {TICKER.get(t, t)} | {v:.0f} | {v - 100:+.0f}% |" for t, v in relatif.dropna().items()]
    dd = intensitas.ringkasan_drawdown(harga_lebar).head(n_teratas)
    if not dd.empty:
        baris += ["", "## Drawdown terdalam", "", "| Saham | Drawdown maks | Tanggal dasar | Drawdown kini |", "|---|---|---|---|"]
        baris += [f"| {TICKER.get(d.ticker, d.ticker)} | {d.drawdown_maks * 100:.0f}% | {pd.Timestamp(d.tanggal_dasar):%d %b %Y} | {d.drawdown_kini * 100:.0f}% |"
                  for d in dd.itertuples()]
    if not peristiwa.empty:
        kategori = peristiwa["kategori"].value_counts()
        kategori = kategori.reindex(sorted(kategori.index, key=lambda k: (-kategori[k], k)))
        baris += ["", "## Peristiwa per kategori", "", "| Kategori | Peristiwa |", "|---|---|"]
        baris += [f"| {k} | {v} |" for k, v in kategori.items()]
        kawasan = peristiwa["kawasan"].value_counts()
        kawasan = kawasan.reindex(sorted(kawasan.index, key=lambda k: (-kawasan[k], k))).head(n_teratas)
        baris += ["", "## Kawasan terbanyak", "", "| Kawasan | Peristiwa |", "|---|---|"]
        baris += [f"| {k} | {v} |" for k, v in kawasan.items()]
    baris += ["", "_Sumber: Yahoo Finance, UCDP, kurasi peristiwa manual; diolah di PLTR War Index._"]
    return "\n".join(baris)


def teks_bagikan(harga_lebar: pd.DataFrame, peristiwa: pd.DataFrame, saham: str = "PLTR", patokan: str = "SPY", batas: int = 280) -> str:
    """Satu paragraf pendek (maks. `batas` karakter) yang merangkum kinerja saham vs patokan, siap ditempel ke media sosial."""
    if harga_lebar.empty or saham not in harga_lebar.columns:
        return f"PLTR War Index: belum ada data harga untuk {saham}."
    relatif = intensitas.kinerja_relatif(harga_lebar).ffill().iloc[-1]
    awal = pd.Timestamp(harga_lebar[saham].first_valid_index())
    teks = f"PLTR War Index: sejak {awal:%b %Y} saham {saham} {relatif[saham] - 100:+.0f}%"
    if patokan in relatif.index and pd.notna(relatif[patokan]):
        teks += f" vs {patokan} {relatif[patokan] - 100:+.0f}%"
    dd = intensitas.ringkasan_drawdown(harga_lebar[[saham]])
    if not dd.empty:
        teks += f", drawdown terdalam {dd.iloc[0]['drawdown_maks'] * 100:.0f}%"
    teks += f". {len(peristiwa)} peristiwa perang diuji dengan event study. #PLTR #saham"
    if len(teks) > batas:
        teks = teks[: batas - 1].rstrip() + "…"
    return teks
