"""Tes src/laporan.py: cek kualitas, laporan Markdown, teks bagikan."""
import pandas as pd

from src import laporan
from src import studi_peristiwa as sp
from tests.test_intensitas_data import _konflik


def _idx(hasil: pd.DataFrame) -> pd.DataFrame:
    return hasil.set_index("pemeriksaan")


def _harga(n: int = 80) -> pd.DataFrame:
    tgl = pd.bdate_range("2024-01-01", periods=n)
    pltr = pd.Series(range(10, 10 + n), dtype=float)
    pltr.iloc[n // 2 :] -= 5  # jatuh di tengah lalu naik lagi
    spy = pd.Series([100.0 + i * 0.5 for i in range(n)])
    return pd.concat([
        pd.DataFrame({"tanggal": tgl, "ticker": "PLTR", "close": pltr.values, "adj_close": pltr.values, "volume": 1}),
        pd.DataFrame({"tanggal": tgl, "ticker": "SPY", "close": spy.values, "adj_close": spy.values, "volume": 1}),
    ], ignore_index=True)


def _peristiwa() -> pd.DataFrame:
    return pd.DataFrame({
        "tanggal": pd.to_datetime(["2024-01-15", "2024-02-20", "2024-03-05"]),
        "peristiwa": ["Serangan A", "Gencatan B", "Perang C"],
        "kategori": ["eskalasi", "deeskalasi", "perang_baru"],
        "kawasan": ["Timur Tengah", "Eropa", "Timur Tengah"],
        "keterangan": ["", "", ""],
        "sumber": ["https://a", "https://b", "https://c"],
    })


def test_cek_kualitas_data_uji_bersih():
    hasil = _idx(laporan.cek_kualitas(_harga(), _konflik(), _peristiwa()))
    assert hasil.loc["Baris harga", "nilai"] == "160"
    assert hasil.loc["Hari konflik", "nilai"] == "70" and hasil.loc["Peristiwa perang", "nilai"] == "3"
    assert (hasil["status"] == "ok").all(), hasil[hasil["status"] != "ok"]


def test_cek_kualitas_menangkap_masalah():
    harga, konflik, peristiwa = _harga(), _konflik(), _peristiwa()
    harga.loc[1, "tanggal"] = harga.loc[0, "tanggal"]
    harga.loc[2, "close"] = 0.0
    harga.loc[3, "ticker"] = "ZZZ"
    konflik.loc[1, "tanggal"] = konflik.loc[0, "tanggal"]
    konflik.loc[2, f"korban_{konflik.columns[1][7:]}"] = -3
    konflik.loc[3, "korban_total"] = 999
    konflik = konflik.drop(index=10)
    peristiwa.loc[0, "tanggal"] = pd.Timestamp("2019-01-01")
    peristiwa.loc[1, "sumber"] = ""
    peristiwa.loc[2, "kategori"] = ""
    hasil = _idx(laporan.cek_kualitas(harga, konflik, peristiwa))
    assert hasil.loc["Pasangan tanggal-ticker ganda", "nilai"] == "1"
    assert hasil.loc["Harga close kosong atau ≤ 0", "nilai"] == "1"
    assert hasil.loc["Ticker di luar daftar", "nilai"] == "1"
    assert hasil.loc["Ticker dengan < 60 hari data", "nilai"] == "1"  # ZZZ hanya 1 hari
    assert hasil.loc["Tanggal konflik ganda", "nilai"] == "1"
    assert hasil.loc["Korban negatif", "nilai"] == "1"
    assert hasil.loc["Total korban tidak sama dengan jumlah teater", "nilai"] == "2"  # baris korban -3 dan baris 999
    assert hasil.loc["Hari yang terlewat di deret konflik", "nilai"] == "2"  # tanggal ganda menyisakan lubang + baris 10 dibuang
    assert hasil.loc["Peristiwa di luar rentang harga", "nilai"] == "1"
    assert hasil.loc["Peristiwa tanpa sumber", "status"] == "perhatian"
    assert hasil.loc["Peristiwa tanpa kategori", "nilai"] == "1"


def test_cek_kualitas_kosong():
    hasil = _idx(laporan.cek_kualitas(_harga().iloc[0:0], _konflik().iloc[0:0], _peristiwa().iloc[0:0]))
    assert list(hasil.index) == ["Baris harga", "Hari konflik", "Peristiwa perang"]
    assert (hasil["status"] == "perhatian").all()


def test_laporan_markdown_lengkap():
    lebar = sp.tabel_harga(_harga(), "close")
    teks = laporan.laporan_markdown(lebar, _peristiwa())
    assert teks.startswith("# PLTR War Index: saham Palantir dan perang")
    assert "peristiwa perang yang diuji: **3**" in teks
    assert "## Kinerja sejak awal rentang (awal = 100)" in teks and "| Palantir |" in teks and "| S&P 500 (SPY) |" in teks
    assert "## Drawdown terdalam" in teks
    assert "| eskalasi | 1 |" in teks and "| Timur Tengah | 2 |" in teks


def test_laporan_markdown_kosong():
    lebar = sp.tabel_harga(_harga(), "close").iloc[0:0]
    assert "Tidak ada data harga" in laporan.laporan_markdown(lebar, _peristiwa())


def test_teks_bagikan_lengkap_dan_dipotong():
    lebar = sp.tabel_harga(_harga(), "close")
    teks = laporan.teks_bagikan(lebar, _peristiwa())
    assert teks.startswith("PLTR War Index: sejak Jan 2024 saham PLTR +")
    assert "vs SPY +" in teks and "drawdown terdalam -" in teks
    assert "3 peristiwa perang diuji" in teks and teks.endswith("#PLTR #saham") and len(teks) <= 280
    pendek = laporan.teks_bagikan(lebar, _peristiwa(), batas=40)
    assert len(pendek) <= 40 and pendek.endswith("…")


def test_teks_bagikan_tanpa_saham():
    lebar = sp.tabel_harga(_harga(), "close")[["SPY"]]
    assert "belum ada data harga untuk PLTR" in laporan.teks_bagikan(lebar, _peristiwa())
