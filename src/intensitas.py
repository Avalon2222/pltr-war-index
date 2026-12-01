"""
intensitas.py - Menghubungkan "seberapa panas dunia" (korban konflik UCDP) dengan return saham.

Event study melihat tanggal-tanggal tertentu. Modul ini melihat semuanya sekaligus:
setiap minggu, berapa korban konflik di dunia, dan berapa return PLTR minggu itu?

Catatan penting: korelasi bukan sebab-akibat. Korban konflik juga tercatat dengan jeda
(laporan menyusul), dan harga saham digerakkan banyak hal lain (suku bunga, laporan
keuangan, hype AI). Hasilnya dibaca sebagai petunjuk, bukan bukti.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

TEATER = [
    "Rusia-Ukraina", "Israel-Gaza-Lebanon", "Iran", "Yaman", "Suriah", "Sudan",
    "Etiopia", "Myanmar", "RD Kongo", "Sahel", "Lainnya",
]


def konflik_mingguan(konflik: pd.DataFrame, teater: list[str] | None = None) -> pd.DataFrame:
    """Korban harian -> mingguan (minggu berakhir Jumat, sama seperti minggu bursa).

    `teater` None berarti semua teater (korban_total).
    """
    df = konflik.set_index("tanggal")
    if isinstance(teater, str):   # satu teater sebagai teks, bukan daftar huruf
        teater = [teater]
    if teater:
        # Nama teater yang tidak ada di tabel dulu gagal sebagai KeyError pandas yang menyebut
        # "korban_..." tanpa menyebut pilihan yang sah.
        tersedia = [k[len("korban_"):] for k in df.columns if k.startswith("korban_") and k != "korban_total"]
        asing = [t for t in teater if t not in tersedia]
        if asing:
            raise ValueError(f"Teater tidak dikenal: {asing}. Pilihan: {tersedia}")
        seri = df[[f"korban_{t}" for t in teater]].sum(axis=1)
    else:
        seri = df["korban_total"]
    mingguan = seri.resample("W-FRI")
    hasil = mingguan.sum().to_frame("korban")
    hasil["log_korban"] = np.log1p(hasil["korban"])
    # Minggu pertama/terakhir sering terpotong (data berakhir Rabu, misalnya). Korbannya jadi
    # terlihat turun padahal harinya saja yang kurang, jadi perubahan_log hanya dihitung
    # antara dua minggu yang sama-sama lengkap 7 hari.
    lengkap = mingguan.size() == 7
    hasil["perubahan_log"] = hasil["log_korban"].diff().where(lengkap & lengkap.shift(1, fill_value=False))
    return hasil


def return_mingguan(harga_lebar: pd.DataFrame) -> pd.DataFrame:
    """Harga penutupan harian (kolom = ticker) -> return mingguan (Jumat ke Jumat)."""
    # Harga 0 atau negatif (baris rusak) dianggap tidak ada; kalau tidak, return minggu berikutnya inf.
    return harga_lebar.where(harga_lebar > 0).resample("W-FRI").last().pct_change(fill_method=None)


def gabung_mingguan(konflik: pd.DataFrame, harga_lebar: pd.DataFrame, saham: str = "PLTR",
                    patokan: str | None = "SPY", teater: list[str] | None = None) -> pd.DataFrame:
    """Tabel mingguan: korban, perubahan_log, return saham, return lebih (saham - patokan)."""
    k = konflik_mingguan(konflik, teater)
    r = return_mingguan(harga_lebar)
    # Patokan sama dengan saham: kolomnya jangan dipilih dua kali. Kalau dipilih dua kali, keduanya
    # ikut diganti nama jadi return_saham, lalu df[patokan] melempar KeyError.
    df = k.join(r[list(dict.fromkeys([saham] + ([patokan] if patokan else [])))], how="inner")
    df["return_saham"] = df[saham]
    df["return_lebih"] = df["return_saham"] - (df[patokan] if patokan else 0.0)
    if saham != patokan:
        df = df.drop(columns=saham)
    return df.dropna(subset=["perubahan_log", "return_saham"])


def korelasi_lag(df: pd.DataFrame, kolom_x: str = "perubahan_log", kolom_y: str = "return_lebih",
                 lag_maks: int = 4) -> pd.DataFrame:
    """Korelasi Pearson x(t) dengan y(t + lag).

    lag positif: lonjakan korban minggu ini vs return beberapa minggu SESUDAHNYA.
    lag negatif: return minggu-minggu SEBELUM lonjakan (pasar "tahu duluan"?).
    Batas ±1.96/sqrt(n) = kira-kira batas korelasi yang masih bisa terjadi karena kebetulan.
    """
    baris = []
    # lag_maks negatif dibaca sebagai jangkauannya (|-4| = 4); range(4, -3) kosong tanpa ini.
    lag_maks = abs(int(lag_maks))
    for lag in range(-lag_maks, lag_maks + 1):
        y = df[kolom_y].shift(-lag)
        ok = df[kolom_x].notna() & y.notna()
        n = int(ok.sum())
        r = float(np.corrcoef(df.loc[ok, kolom_x], y[ok])[0, 1]) if n > 2 else float("nan")
        baris.append({"lag": lag, "korelasi": r, "n": n, "batas": 1.96 / np.sqrt(n) if n else np.nan})
    # Kolom tetap ada walau tidak ada lag sama sekali, supaya grafik tidak KeyError.
    return pd.DataFrame(baris, columns=["lag", "korelasi", "n", "batas"])


def minggu_terpanas(df: pd.DataFrame, persentil: float = 0.9) -> pd.DataFrame:
    """Bandingkan return lebih di minggu dengan lonjakan korban terbesar vs minggu lainnya.

    Lonjakan = perubahan_log di atas persentil tertentu (default 10% teratas).
    """
    if not 0 < persentil < 1:
        raise ValueError("persentil harus di antara 0 dan 1, misalnya 0.9")
    batas = df["perubahan_log"].quantile(persentil)
    ada = df["perubahan_log"].notna()  # minggu tanpa angka korban tidak masuk kelompok mana pun
    panas = ada & (df["perubahan_log"] >= batas)
    ringkas = []
    for label, maska in [("Minggu lonjakan korban", panas), ("Minggu lainnya", ada & ~panas)]:
        # Minggu tanpa return patokan (return_lebih NaN) tidak dihitung; kalau ikut, porsi_naik
        # menganggapnya "tidak naik" dan angkanya jadi terlalu kecil.
        x = df.loc[maska, "return_lebih"].dropna()
        ringkas.append({
            "kelompok": label,
            "jumlah_minggu": len(x),
            "rata_return_lebih": float(x.mean()),
            "median_return_lebih": float(x.median()),
            "porsi_naik": float((x > 0).mean()),
        })
    return pd.DataFrame(ringkas)


def korelasi_bergulir(ret_harian: pd.DataFrame, saham: str = "PLTR", pembanding=("ITA", "QQQ"),
                      jendela: int = 120) -> pd.DataFrame:
    """Korelasi bergulir return harian saham dengan beberapa pembanding.

    Dipakai untuk menjawab: PLTR lebih mirip saham pertahanan (ITA) atau saham teknologi (QQQ)?
    """
    # Pembanding yang tidak ada di data (mis. unduhan live gagal untuk satu ticker) dilewati,
    # dan baris hanya dibuang bila SEMUA korelasinya kosong; dengan dropna() biasa, satu
    # pembanding yang kosong total membuat seluruh grafik ikut kosong.
    # Satu ticker sebagai teks ("ITA") jangan sampai diiterasi per huruf ("I", "T", "A").
    if isinstance(pembanding, str):
        pembanding = (pembanding,)
    hasil = {p: ret_harian[saham].rolling(jendela).corr(ret_harian[p]) for p in pembanding if p in ret_harian}
    return pd.DataFrame(hasil, index=ret_harian.index).dropna(how="all")


def kinerja_relatif(harga_lebar: pd.DataFrame, mulai=None) -> pd.DataFrame:
    """Harga dinormalisasi: nilai 100 di tanggal mulai.

    Tiap kolom dibagi harga pertamanya yang tersedia. Saham yang baru melantai setelah `mulai`
    (misalnya PLTR, IPO 30 September 2020) mulai dari 100 di hari pertamanya, bukan NaN semua.
    """
    df = harga_lebar if mulai is None else harga_lebar[harga_lebar.index >= pd.Timestamp(mulai)]
    df = df.dropna(how="all")
    if df.empty:
        return df.copy()  # tanggal mulai setelah data terakhir: tidak ada yang dinormalisasi
    # Harga 0 atau negatif (baris rusak dari sumber data) tidak boleh jadi pembagi: hasilnya
    # inf dan seluruh garis saham itu hilang dari grafik. Pakai harga positif pertama.
    pertama = df.where(df > 0).bfill().iloc[0]
    return df / pertama * 100


def penurunan_dari_puncak(harga_lebar: pd.DataFrame) -> pd.DataFrame:
    """Drawdown harian dalam persen: seberapa jauh harga di bawah puncak tertinggi sebelumnya (0 = di puncak).

    Harga 0/negatif dianggap tidak ada supaya satu baris rusak tidak membuat drawdown -100%.
    """
    bersih = harga_lebar.where(harga_lebar > 0)
    puncak = bersih.cummax()
    return (bersih / puncak - 1) * 100


def ringkasan_drawdown(harga_lebar: pd.DataFrame) -> pd.DataFrame:
    """Drawdown terdalam per saham beserta tanggalnya, diurutkan dari yang paling dalam."""
    dd = penurunan_dari_puncak(harga_lebar)
    baris = []
    for t in dd.columns:
        seri = dd[t].dropna()
        if seri.empty:
            continue
        baris.append({"ticker": t, "drawdown_maks": float(seri.min()), "tanggal_dasar": seri.idxmin(),
                      "drawdown_kini": float(seri.iloc[-1])})
    hasil = pd.DataFrame(baris, columns=["ticker", "drawdown_maks", "tanggal_dasar", "drawdown_kini"])
    return hasil.sort_values("drawdown_maks", kind="mergesort").reset_index(drop=True)


HARI_BURSA_SETAHUN = 252


def volatilitas_tahunan(ret_harian: pd.DataFrame) -> pd.Series:
    """Volatilitas tahunan dalam persen: simpangan baku return harian x akar 252 hari bursa.

    Saham dengan kurang dari 20 hari data dilewati karena angkanya belum stabil. Hasil diurutkan dari yang paling liar.
    """
    cukup = ret_harian.loc[:, ret_harian.count() >= 20]
    vol = cukup.std() * np.sqrt(HARI_BURSA_SETAHUN) * 100
    return vol.sort_values(ascending=False)


def return_per_tahun(harga_lebar: pd.DataFrame) -> pd.DataFrame:
    """Return per tahun kalender (persen) untuk tiap saham: harga terakhir tahun itu dibanding harga terakhir tahun
    sebelumnya. Tahun pertama sebuah saham (misalnya PLTR 2020, IPO September) dihitung dari harga pertamanya.

    Hasil: index tahun, satu kolom per saham. Tahun tanpa data untuk sebuah saham = NaN.
    """
    if harga_lebar.empty:
        return pd.DataFrame(columns=harga_lebar.columns)
    bersih = harga_lebar.where(harga_lebar > 0)
    akhir = bersih.groupby(bersih.index.year).last()
    awal = bersih.groupby(bersih.index.year).first()
    sebelumnya = akhir.shift(1)
    # Saham yang belum ada di tahun sebelumnya memakai harga pertamanya di tahun berjalan sebagai titik awal.
    dasar = sebelumnya.where(sebelumnya.notna(), awal)
    hasil = (akhir / dasar - 1) * 100
    return hasil.rename_axis("tahun")


def hari_ekstrem(ret_harian: pd.DataFrame, saham: str, peristiwa: pd.DataFrame, n: int = 5, jendela_hari: int = 3) -> pd.DataFrame:
    """N hari dengan return terbesar dan terkecil untuk satu saham, beserta peristiwa perang terdekat
    (dalam ``jendela_hari`` kalender ke belakang) bila ada.

    Membantu mengecek klaim "saham ini melonjak karena perang": kebanyakan hari ekstrem ternyata tidak dekat
    dengan peristiwa apa pun (laporan keuangan, hype AI, dan sebagainya).
    """
    kolom = ["tanggal", "return_pct", "arah", "peristiwa_terdekat", "selisih_hari"]
    seri = ret_harian[saham].dropna() if saham in ret_harian else pd.Series(dtype=float)
    if seri.empty or n <= 0:
        return pd.DataFrame(columns=kolom)
    naik = seri[seri > 0].nlargest(n)
    turun = seri[seri < 0].nsmallest(n)
    ev = peristiwa.dropna(subset=["tanggal"]).sort_values("tanggal")
    baris = []
    for arah, pilih in (("naik", naik), ("turun", turun)):
        for tanggal, r in pilih.items():
            dekat = ev[(ev["tanggal"] <= tanggal) & (ev["tanggal"] >= tanggal - pd.Timedelta(days=jendela_hari))]
            if dekat.empty:
                nama, selisih = "", None
            else:
                terakhir = dekat.iloc[-1]
                nama, selisih = terakhir["peristiwa"], int((tanggal - terakhir["tanggal"]).days)
            baris.append({"tanggal": tanggal, "return_pct": float(r) * 100, "arah": arah,
                          "peristiwa_terdekat": nama, "selisih_hari": selisih})
    return pd.DataFrame(baris, columns=kolom)


def porsi_teater_tahunan(konflik: pd.DataFrame) -> pd.DataFrame:
    """Porsi korban tiap teater konflik per tahun (persen dari total tahun itu), dalam bentuk panjang.

    Teater yang tidak ada kolomnya di tabel dilewati. Tahun tanpa korban sama sekali tidak ditampilkan
    karena porsinya tidak terdefinisi.
    """
    kolom = ["tahun", "teater", "korban", "persen"]
    ada = [t for t in TEATER if f"korban_{t}" in konflik.columns]
    if konflik.empty or not ada:
        return pd.DataFrame(columns=kolom)
    tahun = pd.to_datetime(konflik["tanggal"]).dt.year
    per_tahun = konflik[[f"korban_{t}" for t in ada]].groupby(tahun).sum()
    per_tahun.columns = ada
    total = per_tahun.sum(axis=1)
    per_tahun = per_tahun[total > 0]
    persen = per_tahun.div(per_tahun.sum(axis=1), axis=0) * 100
    panjang = per_tahun.rename_axis("tahun").reset_index().melt("tahun", var_name="teater", value_name="korban")
    panjang["persen"] = persen.rename_axis("tahun").reset_index().melt("tahun", var_name="teater", value_name="p")["p"].values
    return panjang[kolom]
