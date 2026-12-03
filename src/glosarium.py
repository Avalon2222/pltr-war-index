"""Glosarium istilah saham dan peristiwa konflik.

APA: daftar istilah yang sering muncul di aplikasi beserta penjelasan singkatnya, plus pencarian yang
tidak peka huruf besar dan aksen. MENGAPA: banyak singkatan teknis di grafik dan tabel; pembaca baru
bisa langsung mencari artinya tanpa meninggalkan aplikasi.
"""
from __future__ import annotations

import unicodedata
from collections.abc import Mapping

GLOSARIUM: dict[str, str] = {
    'Event study': (
        'Metode untuk mengukur reaksi harga saham di sekitar sebuah peristiwa dibanding pergerakan normal.'
    ),
    'Jendela peristiwa': (
        'Rentang hari bursa sebelum dan sesudah peristiwa yang diamati, misalnya -1 sampai +10.'
    ),
    'Return': (
        'Perubahan harga saham dalam persen.'
    ),
    'Abnormal return': (
        'Return saham dikurangi return patokan pada hari yang sama.'
    ),
    'CAR': (
        'Cumulative Abnormal Return, jumlah abnormal return sepanjang jendela peristiwa.'
    ),
    'Patokan (benchmark)': (
        'Indeks pembanding untuk return normal, misalnya SPY atau QQQ.'
    ),
    'Plasebo': (
        'Uji dengan tanggal acak untuk melihat apakah hasil peristiwa nyata memang lebih besar dari kebetulan.'
    ),
    'Ticker': (
        'Kode saham di bursa, misalnya PLTR untuk Palantir dan LMT untuk Lockheed Martin.'
    ),
    'ETF ITA': (
        'Dana yang melacak saham-saham pertahanan dan dirgantara AS.'
    ),
    'Drawdown': (
        'Penurunan dari puncak tertinggi sebelumnya, dalam persen.'
    ),
    'Intensitas konflik': (
        'Ukuran kekerasan bulanan per teater konflik, dihitung dari jumlah korban.'
    ),
    'Teater': (
        'Wilayah konflik yang dikelompokkan, misalnya Rusia-Ukraina atau Israel-Gaza-Lebanon.'
    ),
}


def normalkan(teks: str) -> str:
    """Huruf kecil, tanpa aksen, spasi dirapikan: "  Café " -> "cafe"."""
    teks = unicodedata.normalize("NFKD", str(teks or ""))
    teks = "".join(c for c in teks if not unicodedata.combining(c))
    return " ".join(teks.casefold().split())


def cari_istilah(kueri: str, glosarium: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    """Istilah yang cocok dengan kueri, sebagai daftar (istilah, penjelasan).

    Cocok di nama istilah didahulukan, lalu cocok di penjelasan; masing-masing urut abjad.
    Kueri kosong mengembalikan seluruh glosarium dalam urutan abjad.
    """
    glosarium = GLOSARIUM if glosarium is None else glosarium
    urut = sorted(glosarium.items(), key=lambda kv: normalkan(kv[0]))
    k = normalkan(kueri)
    if not k:
        return urut
    di_nama = [kv for kv in urut if k in normalkan(kv[0])]
    di_arti = [kv for kv in urut if k not in normalkan(kv[0]) and k in normalkan(kv[1])]
    return di_nama + di_arti
