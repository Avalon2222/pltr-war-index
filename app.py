"""
app.py - PLTR War Index
=======================
Jalankan dengan:   streamlit run app.py

Pertanyaan besarnya: apakah saham Palantir (PLTR) naik setiap kali perang pecah?

Alur file ini (baca dari atas ke bawah):
  1. Konfigurasi halaman + gaya grafik
  2. Muat data: harga saham (Yahoo Finance), daftar peristiwa perang, korban konflik (UCDP)
  3. Sidebar: saham, patokan pasar, jendela peristiwa, kategori
  4. Hitung event study (src/studi_peristiwa.py) dan intensitas konflik (src/intensitas.py)
  5. Tampilkan tab: grafik, satu peristiwa, semua perang, intensitas, pertahanan vs teknologi, data, cara kerja

Penjelasan istilah (abnormal return, CAR, market model) ada di docs/BELAJAR.md.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from src import (
    aksesibel, cuplikan, dua_periode, ekspor_excel, gabung_berkas, glosarium, halaman_cetak, intensitas,
    kamus_data, kesegaran, klasemen, konsentrasi, korelasi, laporan, muat_data, mulai_cepat, paket_data,
    panduan, pencarian, penyaring, sebaran, sitasi, tabel_silang, tautan, tren_periode,
)
from src import studi_peristiwa as sp
from src.ambil_harga import TICKER

# ----------------------------------------------------------------------------
# 0. KONFIGURASI HALAMAN
# ----------------------------------------------------------------------------
st.set_page_config(page_title="PLTR War Index", page_icon="🛰️", layout="wide")

TEMPLATE = "plotly_dark"
AMBER = "#f5b544"
ABU = "#8b93a7"
WARNA_KATEGORI = {
    "perang_baru": "#f87171",
    "eskalasi": "#fb923c",
    "keterlibatan_as": "#60a5fa",
    "deeskalasi": "#34d399",
}
WARNA_TICKER = {
    "PLTR": AMBER, "SPY": "#9ca3af", "QQQ": "#a78bfa", "ITA": "#34d399",
    "LMT": "#60a5fa", "NOC": "#22d3ee", "RTX": "#f472b6", "GD": "#facc15",
}
WARNA_TEATER = {
    "Rusia-Ukraina": "#60a5fa", "Israel-Gaza-Lebanon": "#f87171", "Iran": "#fb923c", "Yaman": "#facc15",
    "Suriah": "#a78bfa", "Sudan": "#f472b6", "Etiopia": "#34d399", "Myanmar": "#22d3ee",
    "RD Kongo": "#c084fc", "Sahel": "#fdba74", "Lainnya": "#4b5563",
}
DISCLAIMER = (
    "ℹ️ Harga saham dari **Yahoo Finance**, korban konflik dari **UCDP** (Uppsala Conflict Data Program), dan "
    "daftar peristiwa dikurasi manual dengan tautan sumber. Ini proyek analisis data untuk edukasi, **bukan "
    "saran investasi**, dan tidak berafiliasi dengan Palantir Technologies."
)


def rapikan(fig: go.Figure, tinggi: int = 420, legenda_bawah: bool = False) -> go.Figure:
    """Gaya seragam semua grafik: latar gelap transparan, grid tipis, legenda di atas."""
    fig.update_layout(
        template=TEMPLATE,
        height=tinggi,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=20, t=70, b=10),
        title=dict(y=0.97, yanchor="top", x=0, xanchor="left", font=dict(size=15)),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None),
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif"),
        hoverlabel=dict(font_size=12),
    )
    if legenda_bawah:
        fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.12, xanchor="left", x=0, title=None),
                          margin=dict(l=10, r=20, t=50, b=10))
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#262b3a", zeroline=False)
    return fig


def persen(x: float, desimal: int = 1, tanda: bool = True) -> str:
    if x is None or not np.isfinite(x):
        return "–"
    teks = f"{x * 100:+.{desimal}f}%" if tanda else f"{x * 100:.{desimal}f}%"
    return teks.replace(".", ",")


def ribuan(angka: float) -> str:
    return f"{int(round(angka)):,}".replace(",", ".")


BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def tanggal_id(ts) -> str:
    """Timestamp -> '24 Feb 2022' dengan nama bulan Indonesia."""
    if pd.isna(ts):
        return "–"
    ts = pd.Timestamp(ts)
    return f"{ts.day:02d} {BULAN[ts.month - 1]} {ts.year}"


def bulan_tahun(seri: pd.Series) -> pd.Series:
    return seri.map(lambda t: f"{BULAN[t.month - 1]} {t.year}")


def belajar(teks: str) -> None:
    """Kotak penjelasan yang hanya muncul saat Mode belajar aktif."""
    if st.session_state.get("mode_belajar"):
        st.info(teks, icon="🎓")


# ----------------------------------------------------------------------------
# 1. MUAT DATA
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Memuat semua berkas data…")
def muat_tabel_pencarian():
    """Semua berkas tabel di data/ sebagai teks, dimuat sekali untuk kotak 🔍 Cari di semua data."""
    return pencarian.muat_semua()


@st.cache_data(show_spinner="Memuat berkas data berwaktu…")
def muat_tabel_periode():
    """Berkas data yang punya kolom waktu, dimuat sekali untuk 📆 Bandingkan dua periode dan 📈 Tren per periode."""
    return dua_periode.muat_berkas_waktu()

@st.cache_data(show_spinner="Memuat berkas data berkategori…")
def muat_tabel_klasemen():
    """Berkas data yang punya kolom kategori, dimuat sekali untuk 🏆 Klasemen."""
    return klasemen.muat_berkas_kategori()


@st.cache_data(show_spinner="Memuat berkas data untuk disaring…")
def muat_tabel_penyaring():
    """Berkas data yang punya kolom yang bisa disaring, dimuat sekali untuk 🎛️ Saring tabel per kolom."""
    return penyaring.muat_berkas_tabel()

@st.cache_data(show_spinner="Memuat berkas data untuk tabel silang…")
def muat_tabel_silang():
    """Berkas data yang punya minimal dua sumbu kategori, dimuat sekali untuk 🧮 Tabel silang."""
    return tabel_silang.muat_berkas_silang()


@st.cache_data(show_spinner="Memuat berkas data untuk korelasi…")
def muat_tabel_korelasi():
    """Berkas data yang punya pasangan kolom angka, dimuat sekali untuk 🔗 Korelasi dua kolom."""
    return korelasi.muat_berkas_korelasi()


@st.cache_data(show_spinner="Memuat berkas data untuk sebaran…")
def muat_tabel_sebaran():
    """Berkas data yang punya kolom angka, dimuat sekali untuk 📐 Sebaran & pencilan."""
    return sebaran.muat_berkas_sebaran()


@st.cache_data(show_spinner="Menyiapkan paket data…")
def muat_paket_data(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + ZIP paket data; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    isi = paket_data.daftar_isi()
    return isi, paket_data.buat_zip(isi)


@st.cache_data(show_spinner="Memuat berkas data…")
def muat_tabel_cetak(tanda: tuple) -> dict[str, pd.DataFrame]:
    """Semua berkas tabel di data/ untuk 🖨️ Halaman cetak dan 🧩 Gabung; ``tanda`` berubah begitu isi foldernya berubah."""
    return ekspor_excel.muat_tabel_semua()


@st.cache_data(show_spinner="Mencari kolom yang cocok…", max_entries=50)
def saran_kunci_gabung(tanda: tuple, utama: str, pelengkap: str) -> list:
    """Pasangan kolom yang isinya cocok di dua berkas, untuk 🧩 Gabung dua berkas."""
    tabel = muat_tabel_cetak(tanda)
    return gabung_berkas.saran_kunci(tabel[utama], tabel[pelengkap])


@st.cache_data(show_spinner="Menggabungkan berkas…", max_entries=10)
def susun_gabungan(tanda: tuple, utama: str, pelengkap: str, kolom_utama: str, kolom_pelengkap: str, cara: str) -> tuple:
    """Hasil gabungan dua berkas beserta CSV-nya, supaya tidak dihitung ulang di setiap klik."""
    tabel = muat_tabel_cetak(tanda)
    hasil = gabung_berkas.gabung(tabel[utama], tabel[pelengkap], kolom_utama, kolom_pelengkap, cara, pelengkap)
    return hasil, gabung_berkas.csv_gabungan(hasil)


@st.cache_data(show_spinner="Menyusun halaman cetak…", max_entries=20)
def susun_halaman_cetak(tanda: tuple, berkas: str, kolom: tuple[str, ...], baris: int, tanggal) -> str:
    """HTML halaman cetak; disimpan supaya ringkasan kolomnya tidak dihitung ulang di setiap klik."""
    return halaman_cetak.buat_html(berkas, muat_tabel_cetak(tanda)[berkas], list(kolom), baris, tanggal)


@st.cache_data(show_spinner="Menyusun buku kerja Excel…")
def muat_ekspor_excel(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + buku kerja Excel semua tabel; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    tabel = ekspor_excel.muat_tabel_semua()
    return ekspor_excel.daftar_isi(tabel), ekspor_excel.buat_excel(tabel)


@st.cache_data(show_spinner="Menyusun kamus data…")
def muat_kamus_data():
    """Ringkasan setiap kolom di semua berkas data, dibuat sekali untuk 📒 Kamus data."""
    return kamus_data.buat_kamus()


@st.cache_data(ttl=6 * 3600, show_spinner="Mengambil harga saham terbaru...")
def ambil_harga(live: bool):
    return muat_data.muat_harga(live)


@st.cache_data
def ambil_lainnya():
    return muat_data.muat_peristiwa(), muat_data.muat_konflik(), muat_data.muat_laporan()


@st.cache_data(show_spinner="Menjalankan event study...")
def hitung_studi(harga: pd.DataFrame, peristiwa: pd.DataFrame, laporan_keuangan: pd.DataFrame, saham: str,
                 patokan: str | None, jendela: tuple[int, int]):
    ret = sp.tabel_return(harga)
    return sp.studi_semua(ret, peristiwa, saham, patokan, jendela, laporan_keuangan)


@st.cache_data(show_spinner="Membuat 1.000 tanggal acak untuk uji plasebo...")
def hitung_plasebo(harga: pd.DataFrame, n: int, saham: str, patokan: str | None, jendela: tuple[int, int]):
    return sp.uji_plasebo(sp.tabel_return(harga), n, saham, patokan, jendela, n_ulang=1000)


peristiwa_semua, konflik, laporan_keuangan = ambil_lainnya()

# ----------------------------------------------------------------------------
# 2. SIDEBAR
# ----------------------------------------------------------------------------
with st.sidebar:
    # APA: nilai awal filter bisa datang dari URL, dibaca sekali per sesi. MENGAPA: tautan yang dibagikan
    # membuka tampilan yang sama, dan URL rusak cukup diabaikan.
    if "params_awal" not in st.session_state:
        st.session_state.params_awal = st.query_params.to_dict()
    params_url = st.session_state.params_awal

    st.markdown("### ⚙️ Pengaturan")
    saham = st.selectbox(
        "Saham yang diuji", list(TICKER), index=list(TICKER).index(tautan.baca_pilihan(params_url, "saham", list(TICKER), list(TICKER)[0])), format_func=lambda t: f"{t} · {TICKER[t]}",
        help="Default PLTR. Coba ganti ke LMT atau ITA untuk membandingkan dengan saham pertahanan klasik.",
    )
    pilihan_patokan = {"SPY": "S&P 500 (SPY)", "QQQ": "Nasdaq-100 (QQQ)", "ITA": "ETF pertahanan (ITA)",
                       None: "Tanpa patokan (rata-rata saham itu sendiri)"}
    patokan = st.selectbox(
        "Patokan pasar (market model)", list(pilihan_patokan),
        index=list(pilihan_patokan).index(tautan.baca_pilihan(params_url, "patokan", list(pilihan_patokan), "SPY")), format_func=lambda k: pilihan_patokan[k],
        help="Return 'normal' dihitung dari hubungan saham dengan patokan ini selama 120 hari bursa sebelum peristiwa.",
    )
    if patokan == saham:
        st.warning("Saham dan patokan sama; patokan diganti ke SPY.")
        patokan = "SPY" if saham != "SPY" else "QQQ"
    jendela = st.slider("Jendela peristiwa (hari bursa)", -10, 40, tautan.baca_rentang(params_url, "jendela", -10, 40, (-1, 10)),
                        help="Hari 0 = hari bursa pertama pada/setelah peristiwa. (-1, 10) = sehari sebelum s/d 10 hari sesudah.")
    if jendela[0] > 0:
        jendela = (0, jendela[1])
    if jendela[1] < 1:
        jendela = (jendela[0], 1)
    kategori = st.multiselect(
        "Jenis peristiwa", muat_data.URUTAN_KATEGORI,
        default=tautan.baca_daftar(params_url, "kategori", muat_data.URUTAN_KATEGORI, muat_data.URUTAN_KATEGORI),
        format_func=lambda k: muat_data.KATEGORI[k],
    )
    buang_laporan = st.checkbox(
        "Buang peristiwa yang bertabrakan dengan laporan_keuangan keuangan PLTR", value=False,
        help="Laporan kuartalan sering menggerakkan PLTR 10-30% dalam sehari. Kalau jatuh di jendela yang sama, "
             "gerakannya sulit dipisahkan dari efek perang.",
    )
    # APA: filter aktif ditulis ke URL. MENGAPA: alamat halaman bisa disalin untuk membagikan tampilan ini;
    # nilai bawaan tidak ditulis supaya tautan tetap pendek.
    nilai_url = {"saham": saham, "patokan": patokan, "jendela": jendela, "kategori": kategori}
    bawaan_url = {"saham": list(TICKER)[0], "patokan": "SPY", "jendela": (-1, 10), "kategori": muat_data.URUTAN_KATEGORI}
    tautan.terapkan(st.query_params, tautan.buat_params(nilai_url, bawaan_url), list(bawaan_url))
    st.caption("🔗 Filter tersimpan di alamat halaman. Salin URL untuk membagikan tampilan ini.")

    live = st.toggle("Harga live dari Yahoo Finance", value=True,
                     help="Kalau gagal, otomatis memakai snapshot mingguan di data/harga_saham.csv.")
    st.toggle("🎓 Mode belajar", key="mode_belajar", help="Tampilkan penjelasan singkat di setiap bagian.")
    st.divider()
    st.caption("Kode: [github.com/Avalon2222/pltr-war-index](https://github.com/Avalon2222/pltr-war-index)")

harga, sumber_harga = ambil_harga(live)
harga_lebar = sp.tabel_harga(harga, "close")
harga_adj = sp.tabel_harga(harga, "adj_close")
ret = sp.tabel_return(harga)

peristiwa = peristiwa_semua[peristiwa_semua["kategori"].isin(kategori)]
ringkasan, detail = hitung_studi(harga, peristiwa_semua, laporan_keuangan, saham, patokan, jendela)
if not ringkasan.empty:
    ringkasan["label_kategori"] = ringkasan["kategori"].map(muat_data.KATEGORI)
terpilih = ringkasan[ringkasan["kategori"].isin(kategori)]
if buang_laporan:
    terpilih = terpilih[terpilih["laporan_keuangan"].isna()]

# ----------------------------------------------------------------------------
# 3. HEADER + ANGKA RINGKASAN
# ----------------------------------------------------------------------------
st.markdown(
    f"<h1 style='margin-bottom:0'>🛰️ PLTR War Index</h1>"
    f"<p style='color:{ABU};font-size:1.05rem;margin-top:4px'>Does war pay? Saham Palantir diuji terhadap "
    f"{len(peristiwa_semua)} peristiwa perang dan gencatan senjata sejak IPO 2020.</p>",
    unsafe_allow_html=True,
)
st.caption(DISCLAIMER)

if terpilih.empty:
    st.warning("Tidak ada peristiwa yang cocok dengan filter. Tambahkan jenis peristiwa di sidebar.")
    st.stop()

plasebo = hitung_plasebo(harga, len(terpilih), saham, patokan, jendela)
car_rata = float(terpilih["car"].mean())
p_acak = sp.p_plasebo(car_rata, plasebo)
# Reaksi terbesar/terburuk diambil dari peristiwa yang TIDAK bertabrakan dengan laporan_keuangan keuangan,
# supaya yang tampil benar-benar efek perang (kalau semuanya bertabrakan, pakai semua).
bersih = terpilih[terpilih["laporan_keuangan"].isna()]
bersih = bersih if not bersih.empty else terpilih
terbaik = bersih.loc[bersih["car"].idxmax()]
terburuk = bersih.loc[bersih["car"].idxmin()]
nama_patokan = pilihan_patokan[patokan].split(" (")[0] if patokan else "rata-rata sendiri"

k1, k2, k3, k4 = st.columns(4)
k1.metric(f"Rata-rata CAR {saham}", persen(car_rata),
          help=f"Rata-rata abnormal return kumulatif hari {jendela[0]} s/d +{jendela[1]} di {len(terpilih)} peristiwa.")
k2.metric("Peristiwa signifikan (p < 0,05)", f"{int((terpilih['p_value'] < 0.05).sum())} dari {len(terpilih)}",
          help="Secara kebetulan saja, sekitar 5% peristiwa akan terlihat 'signifikan'.")
k3.metric("p-value vs tanggal acak", f"{p_acak:.2f}".replace(".", ","),
          help="Uji plasebo: seberapa sering 1.000 kumpulan tanggal acak menghasilkan rata-rata CAR seekstrem ini.")
k4.metric("Reaksi terbesar", persen(terbaik["car"]), terbaik["peristiwa"], delta_color="off",
          help="Tanpa peristiwa yang bertabrakan dengan laporan_keuangan keuangan PLTR.")

if p_acak >= 0.05:
    vonis = (f"**Vonis:** secara rata-rata, {saham} **tidak** bergerak lebih aneh setelah perang dibanding hari-hari acak "
             f"(p = {p_acak:.2f}). Tapi beberapa perang besar memang membuatnya melonjak; lihat tab *All wars*.")
else:
    arah = "naik" if car_rata > 0 else "turun"
    vonis = (f"**Vonis:** dengan pengaturan ini, {saham} cenderung **{arah}** setelah peristiwa perang, dan pola ini "
             f"jarang muncul dari tanggal acak (p = {p_acak:.2f}).")
st.markdown(vonis.replace("0.", "0,"))
sumber_teks = "live dari Yahoo Finance" if sumber_harga == "live" else "snapshot mingguan (Yahoo Finance)"
st.caption(f"Harga {sumber_teks}, terakhir {tanggal_id(harga['tanggal'].max())}. "
           f"Korban konflik UCDP sampai {tanggal_id(konflik['tanggal'].max())}.")

# APA: tanggal terakhir tiap dataset + umurnya, ringkasannya tampil di sidebar.
# MENGAPA: pembaca langsung tahu seberapa baru data yang dilihat, dan pipeline pembaruan
# yang macet cepat terlihat.
KESEGARAN = [
    kesegaran.ringkas_dataset("Harga saham", harga["tanggal"], "mingguan"),
    kesegaran.ringkas_dataset("Korban konflik harian (UCDP)", konflik["tanggal"], "bulanan"),
    kesegaran.ringkas_dataset("Laporan keuangan PLTR", laporan_keuangan["tanggal_rilis"], "kuartalan"),
    kesegaran.ringkas_dataset("Peristiwa perang (kurasi)", peristiwa_semua["tanggal"], "statis"),
]
st.sidebar.caption(kesegaran.teks_lencana(KESEGARAN[0]))
tampil_tips = st.sidebar.toggle("💡 Tips per tab", value=True,
                                 help="Satu tips singkat di atas setiap tab, berganti setiap hari.")


def tampilkan_tip(label: str) -> None:
    """Satu tips singkat di atas tab, berganti setiap hari (lihat src/panduan.py)."""
    tip = panduan.tip_hari_ini(label) if tampil_tips else None
    if tip:
        st.caption(panduan.teks_tip(tip))


LABEL_TAB = ["📈 War chart", "🎯 Single event", "📊 All wars", "🔥 War intensity", "🛡️ Defense or tech?",
             "🗂️ Data & sources", "⚙️ How it works"]
# APA: tiga langkah pertama untuk pengunjung baru (lihat src/mulai_cepat.py). MENGAPA: aplikasi ini punya
# banyak tab; pengunjung yang baru datang langsung tahu harus mulai dari mana.
with st.expander(mulai_cepat.JUDUL, expanded=False):
    st.markdown(mulai_cepat.teks_mulai(LABEL_TAB))
tab_grafik, tab_satu, tab_semua, tab_intensitas, tab_tech, tab_data, tab_cara = st.tabs(LABEL_TAB)

# ----------------------------------------------------------------------------
# 4a. GRAFIK HARGA + PERISTIWA
# ----------------------------------------------------------------------------
with tab_grafik:
    tampilkan_tip(LABEL_TAB[0])
    belajar("Garis oranye adalah harga penutupan saham. Setiap titik berwarna adalah satu peristiwa perang. "
            "Arahkan kursor ke titik untuk melihat nama peristiwanya, lalu lihat apakah harganya naik setelah itu. "
            "Grafik bawah menunjukkan korban konflik dunia per minggu menurut UCDP.")
    c1, c2 = st.columns([3, 1])
    with c2:
        skala_log = st.toggle("Skala logaritmik", value=True,
                              help="PLTR naik ~18x sejak IPO. Skala log membuat kenaikan 10% terlihat sama besar di 2021 maupun 2026.")
        bandingkan = st.multiselect("Bandingkan dengan", [t for t in TICKER if t != saham], default=["ITA"])
        tampil_teater = st.toggle("Pecah korban per teater konflik", value=True)
    with c1:
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.68, 0.32], vertical_spacing=0.04)
        seri = harga_lebar[saham].dropna()
        fig.add_trace(go.Scatter(x=seri.index, y=seri, name=saham, line=dict(color=WARNA_TICKER.get(saham, AMBER), width=2),
                                 hovertemplate="%{x|%d %b %Y}<br>$%{y:,.2f}<extra>" + saham + "</extra>"), row=1, col=1)
        for t in bandingkan:
            # Pembanding dinormalisasi supaya mulai dari harga yang sama dengan saham utama.
            s = harga_adj[t].dropna()
            s = s / s.iloc[0] * harga_adj[saham].dropna().iloc[0]
            fig.add_trace(go.Scatter(x=s.index, y=s, name=f"{t} (dinormalisasi)", line=dict(color=WARNA_TICKER[t], width=1.2),
                                     opacity=0.8, hovertemplate="%{x|%d %b %Y}<extra>" + t + "</extra>"), row=1, col=1)
        for kat in kategori:
            ev = peristiwa[peristiwa["kategori"] == kat].copy()
            ev = ev[ev["tanggal"] >= seri.index.min()]
            if ev.empty:
                continue
            pos = [sp.posisi_hari_nol(seri.index, t) for t in ev["tanggal"]]
            ev["hari_nol"] = [seri.index[p] if p is not None else pd.NaT for p in pos]
            ev["harga"] = [seri.iloc[p] if p is not None else np.nan for p in pos]
            ev = ev.dropna(subset=["harga"])
            fig.add_trace(go.Scatter(
                x=ev["hari_nol"], y=ev["harga"], mode="markers", name=muat_data.KATEGORI[kat],
                marker=dict(color=WARNA_KATEGORI[kat], size=10, line=dict(color="#0e1117", width=1.5)),
                customdata=np.stack([ev["peristiwa"], ev["tanggal"].map(tanggal_id)], axis=-1),
                hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>" + saham + " $%{y:,.2f}<extra></extra>",
            ), row=1, col=1)

        mingguan = konflik.set_index("tanggal").resample("W-FRI").sum(numeric_only=True)
        mingguan = mingguan[mingguan.index >= seri.index.min() - pd.Timedelta(days=7)]
        if tampil_teater:
            for teater in intensitas.TEATER:
                fig.add_trace(go.Bar(x=mingguan.index, y=mingguan[f"korban_{teater}"], name=teater,
                                     marker_color=WARNA_TEATER[teater], showlegend=False,
                                     hovertemplate="%{x|%d %b %Y}<br>" + teater + ": %{y:,.0f}<extra></extra>"), row=2, col=1)
            fig.update_layout(barmode="stack", bargap=0)
        else:
            fig.add_trace(go.Bar(x=mingguan.index, y=mingguan["korban_total"], name="Korban per minggu",
                                 marker_color="#f87171", showlegend=False,
                                 hovertemplate="%{x|%d %b %Y}<br>%{y:,.0f} korban<extra></extra>"), row=2, col=1)
        if skala_log:
            fig.update_yaxes(type="log", tickvals=[5, 10, 20, 50, 100, 200, 500], tickprefix="$", row=1, col=1)
        fig.update_yaxes(title_text="Harga (USD)", row=1, col=1)
        fig.update_yaxes(title_text="Korban/minggu", row=2, col=1)
        fig.update_layout(title=f"{TICKER[saham]} vs perang dunia", hovermode="closest")
        aksesibel.tampilkan_grafik(st, "g1", rapikan(fig, 660, legenda_bawah=True), width="stretch")
    st.caption("Korban = perkiraan terbaik (best estimate) UCDP untuk kekerasan bersenjata terorganisasi. "
               "Data 2026 masih rilis awal (UCDP Candidate) dan bisa direvisi.")

    with st.expander(f"Hari paling ekstrem {saham}: ada perang di baliknya?"):
        ekstrem = intensitas.hari_ekstrem(ret, saham, peristiwa_semua, n=5, jendela_hari=3)
        if ekstrem.empty:
            st.caption("Belum ada data return untuk saham ini.")
        else:
            ada = (ekstrem["peristiwa_terdekat"] != "").sum()
            ekstrem["tanggal"] = ekstrem["tanggal"].map(tanggal_id)
            st.dataframe(ekstrem, hide_index=True, width="stretch", column_config={
                "tanggal": "Tanggal", "arah": "Arah",
                "return_pct": st.column_config.NumberColumn("Return harian", format="%+.1f%%"),
                "peristiwa_terdekat": "Peristiwa perang ≤ 3 hari sebelumnya",
                "selisih_hari": st.column_config.NumberColumn("Jarak (hari)", format="%d")})
            st.caption(f"{ada} dari {len(ekstrem)} hari paling ekstrem didahului peristiwa perang dalam 3 hari. "
                       "Hari lainnya biasanya digerakkan laporan_keuangan keuangan, kabar kontrak, atau sentimen saham teknologi.")

# ----------------------------------------------------------------------------
# 4b. SATU PERISTIWA
# ----------------------------------------------------------------------------
with tab_satu:
    tampilkan_tip(LABEL_TAB[1])
    belajar("**Abnormal return (AR)** = return asli dikurangi return yang 'seharusnya' terjadi kalau saham hanya "
            "mengikuti pasar. **CAR** adalah jumlah AR dari hari ke hari. CAR +20% berarti saham naik 20 poin persen "
            "lebih tinggi daripada yang bisa dijelaskan oleh gerakan pasar.")
    pilihan = terpilih.sort_values("tanggal", ascending=False)
    default_id = int(pilihan.loc[pilihan["peristiwa"].str.contains("menginvasi Ukraina")].iloc[0]["id"]) \
        if pilihan["peristiwa"].str.contains("menginvasi Ukraina").any() else int(pilihan.iloc[0]["id"])
    ids = pilihan["id"].astype(int).tolist()
    pid = st.selectbox(
        "Pilih peristiwa", ids, index=ids.index(default_id),
        format_func=lambda i: f"{tanggal_id(peristiwa_semua.loc[i, 'tanggal'])} · {peristiwa_semua.loc[i, 'peristiwa']}",
    )
    p = peristiwa_semua.loc[pid]
    h = detail[pid]
    baris = terpilih.set_index("id").loc[pid]

    st.markdown(f"#### {p['peristiwa']}")
    st.markdown(f"<span style='color:{WARNA_KATEGORI[p['kategori']]}'>● {muat_data.KATEGORI[p['kategori']]}</span> · "
                f"{p['kawasan']} · {tanggal_id(p['tanggal'])} (hari 0 = {tanggal_id(h.hari_nol)}) · "
                f"[sumber]({p['sumber']})", unsafe_allow_html=True)
    st.caption(p["keterangan"])
    if isinstance(baris["laporan_keuangan"], str):
        st.warning(f"⚠️ Laporan keuangan PLTR **{baris['laporan_keuangan']}** jatuh di dalam jendela ini. "
                   "Sebagian (bisa juga sebagian besar) gerakan harga kemungkinan berasal dari laporan_keuangan itu, bukan dari perang.")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric(f"CAR hari {jendela[0]} s/d +{jendela[1]}", persen(h.car))
    m2.metric("Abnormal return hari 0", persen(baris["ar_hari0"]))
    m3.metric("t-stat / p-value", f"{h.t_stat:.2f} / {h.p_value:.3f}".replace(".", ","),
              "signifikan" if h.signifikan else "tidak signifikan", delta_color="normal" if h.signifikan else "off")
    m4.metric(f"Beta terhadap {patokan or '—'}", f"{h.beta:.2f}".replace(".", ","),
              help="Beta 1,5 = kalau pasar naik 1%, saham ini biasanya naik 1,5%.")

    # Saham pembanding dihitung dengan pengaturan yang sama.
    pembanding = [t for t in ["PLTR", "ITA", "LMT", "QQQ"] if t not in (saham, patokan)]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.7, 0.3], vertical_spacing=0.06)
    tab = h.tabel
    fig.add_trace(go.Scatter(x=tab["hari_relatif"], y=tab["car"] * 100, name=f"CAR {saham}",
                             line=dict(color=WARNA_TICKER.get(saham, AMBER), width=3), mode="lines+markers",
                             hovertemplate="Hari %{x}<br>CAR %{y:.1f}%<extra>" + saham + "</extra>"), row=1, col=1)
    for t in pembanding:
        hp = sp.studi_satu(ret, p["tanggal"], t, patokan, jendela)
        if hp is not None:
            fig.add_trace(go.Scatter(x=hp.tabel["hari_relatif"], y=hp.tabel["car"] * 100, name=f"CAR {t}",
                                     line=dict(color=WARNA_TICKER[t], width=1.5, dash="dot"),
                                     hovertemplate="Hari %{x}<br>CAR %{y:.1f}%<extra>" + t + "</extra>"), row=1, col=1)
    fig.add_trace(go.Bar(x=tab["hari_relatif"], y=tab["ar"] * 100, name=f"AR harian {saham}",
                         marker_color=[AMBER if v >= 0 else "#f87171" for v in tab["ar"]], opacity=0.8, showlegend=False,
                         hovertemplate="Hari %{x}<br>AR %{y:.2f}%<extra></extra>"), row=2, col=1)
    for n_baris in (1, 2):
        fig.add_vline(x=0, line_dash="dash", line_color=ABU, row=n_baris, col=1)
        fig.add_hline(y=0, line_color="#3a4152", row=n_baris, col=1)
    fig.update_xaxes(title_text="Hari bursa relatif terhadap peristiwa (garis putus-putus = hari 0)", row=2, col=1)
    fig.update_yaxes(title_text="CAR (%)", row=1, col=1)
    fig.update_yaxes(title_text="AR harian (%)", row=2, col=1)
    fig.update_layout(title=f"Abnormal return kumulatif di sekitar peristiwa (patokan: {nama_patokan})")
    aksesibel.tampilkan_grafik(st, "g2", rapikan(fig, 520), width="stretch")

    with st.expander("Tabel harian"):
        tampil = tab.assign(tanggal=tab["tanggal"].dt.strftime("%Y-%m-%d"))
        for kol in ["return", "return_normal", "ar", "car"]:
            tampil[kol] = (tampil[kol] * 100).round(2)
        st.dataframe(tampil.rename(columns={"return": "return (%)", "return_normal": "return normal (%)",
                                            "ar": "AR (%)", "car": "CAR (%)"}), hide_index=True, width="stretch")
        st.caption(f"Market model dari 120 hari bursa ({sp.JENDELA_ESTIMASI[0]} s/d {sp.JENDELA_ESTIMASI[1]}): "
                   f"return normal = {h.alpha * 100:.3f}% + {h.beta:.2f} × return {patokan or '—'}. "
                   f"Simpangan baku residual {h.sigma * 100:.2f}% per hari.")

# ----------------------------------------------------------------------------
# 4c. SEMUA PERANG
# ----------------------------------------------------------------------------
with tab_semua:
    tampilkan_tip(LABEL_TAB[2])
    belajar("Satu peristiwa bisa kebetulan. Di sini semua peristiwa digabung: kalau perang memang menguntungkan "
            "Palantir, rata-rata CAR-nya harus jelas di atas nol **dan** lebih ekstrem dibanding tanggal acak. "
            "Itulah gunanya uji plasebo di bagian bawah.")
    c1, c2 = st.columns([1.15, 1])
    with c1:
        fig = go.Figure()
        for kat in kategori:
            ids_kat = terpilih.loc[terpilih["kategori"] == kat, "id"].tolist()
            if not ids_kat:
                continue
            rr = sp.rata_rata_car(detail, ids_kat)
            warna = WARNA_KATEGORI[kat]
            if len(ids_kat) > 2:
                fig.add_trace(go.Scatter(
                    x=np.concatenate([rr["hari_relatif"], rr["hari_relatif"][::-1]]),
                    y=np.concatenate([rr["batas_atas"], rr["batas_bawah"][::-1]]) * 100,
                    fill="toself", fillcolor=warna, opacity=0.12, line=dict(width=0), hoverinfo="skip", showlegend=False))
            fig.add_trace(go.Scatter(x=rr["hari_relatif"], y=rr["car_rata"] * 100,
                                     name=f"{muat_data.KATEGORI[kat]} (n={len(ids_kat)})", line=dict(color=warna, width=2.5),
                                     hovertemplate="Hari %{x}<br>CAR rata-rata %{y:.1f}%<extra></extra>"))
        semua = sp.rata_rata_car(detail, terpilih["id"].tolist())
        fig.add_trace(go.Scatter(x=semua["hari_relatif"], y=semua["car_rata"] * 100, name=f"Semua (n={len(terpilih)})",
                                 line=dict(color="#e8e8e8", width=2, dash="dash")))
        fig.add_vline(x=0, line_dash="dash", line_color=ABU)
        fig.add_hline(y=0, line_color="#3a4152")
        fig.update_xaxes(title_text="Hari bursa relatif")
        fig.update_yaxes(title_text="CAR rata-rata (%)")
        fig.update_layout(title=f"Rata-rata CAR {saham} per jenis peristiwa (pita = interval kepercayaan 95%)")
        aksesibel.tampilkan_grafik(st, "g3", rapikan(fig, 480, legenda_bawah=True), width="stretch")
    with c2:
        per_kat = (terpilih.groupby("kategori")
                   .agg(n=("car", "size"), car_rata=("car", "mean"), median=("car", "median"),
                        porsi_naik=("car", lambda s: (s > 0).mean()), signifikan=("p_value", lambda s: (s < 0.05).sum()))
                   .reindex([k for k in muat_data.URUTAN_KATEGORI if k in kategori]).dropna(subset=["n"]))
        st.markdown("##### Ringkasan per jenis")
        st.dataframe(
            pd.DataFrame({
                "Jenis": [muat_data.KATEGORI[k] for k in per_kat.index],
                "n": per_kat["n"].astype(int),
                "CAR rata-rata": per_kat["car_rata"].map(persen),
                "Median": per_kat["median"].map(persen),
                "Porsi naik": per_kat["porsi_naik"].map(lambda x: persen(x, 0, False)),
                "Signifikan": per_kat["signifikan"].astype(int),
            }), hide_index=True, width="stretch")
        tanpa_lap = terpilih[terpilih["laporan_keuangan"].isna()]
        st.markdown(
            f"- **Perang baru pecah** dan **eskalasi** rata-rata membuat {saham} bergerak "
            f"{persen(terpilih.loc[terpilih['kategori'].isin(['perang_baru', 'eskalasi']), 'car'].mean())}, "
            f"sedangkan **gencatan senjata** {persen(terpilih.loc[terpilih['kategori'] == 'deeskalasi', 'car'].mean())}.\n"
            f"- Tanpa peristiwa yang bertabrakan dengan laporan_keuangan keuangan ({len(tanpa_lap)} peristiwa), rata-rata CAR "
            f"menjadi {persen(tanpa_lap['car'].mean())}.\n"
            f"- Reaksi terbesar tanpa gangguan laporan_keuangan keuangan: **{terbaik['peristiwa']}** ({persen(terbaik['car'])}). "
            f"Terburuk: **{terburuk['peristiwa']}** ({persen(terburuk['car'])})."
        )

    urut = terpilih.sort_values("car")
    teks_lap = np.where(urut["laporan_keuangan"].notna(), " ⚠️ laporan_keuangan " + urut["laporan_keuangan"].fillna(""), "")
    fig = go.Figure(go.Bar(
        y=urut["peristiwa"] + " (" + bulan_tahun(urut["tanggal"]) + ")", x=urut["car"] * 100, orientation="h",
        marker=dict(color=[WARNA_KATEGORI[k] for k in urut["kategori"]],
                    line=dict(color=["#ffffff" if p < 0.05 else "rgba(0,0,0,0)" for p in urut["p_value"]], width=1.5)),
        customdata=np.stack([urut["p_value"], teks_lap], axis=-1),
        hovertemplate="<b>%{y}</b><br>CAR %{x:.1f}%<br>p = %{customdata[0]:.3f}%{customdata[1]}<extra></extra>",
    ))
    fig.add_vline(x=0, line_color="#3a4152")
    fig.update_xaxes(title_text=f"CAR hari {jendela[0]} s/d +{jendela[1]} (%)")
    fig.update_layout(title="CAR setiap peristiwa (garis tepi putih = signifikan p < 0,05)")
    aksesibel.tampilkan_grafik(st, "g4", rapikan(fig, max(420, 19 * len(urut))), width="stretch")

    st.markdown("##### 🎲 Uji plasebo: perang vs tanggal acak")
    c1, c2 = st.columns([2, 1])
    with c1:
        fig = go.Figure(go.Histogram(x=plasebo * 100, nbinsx=50, marker_color="#4b5563", name="Tanggal acak",
                                     hovertemplate="CAR %{x:.1f}%<br>%{y} kali<extra></extra>"))
        fig.add_vline(x=car_rata * 100, line_color=AMBER, line_width=3,
                      annotation_text=f"Perang sungguhan: {persen(car_rata)}", annotation_position="top right")
        fig.update_xaxes(title_text=f"Rata-rata CAR dari {len(terpilih)} tanggal acak (%)")
        fig.update_yaxes(title_text="Frekuensi")
        fig.update_layout(title="1.000 kali memilih tanggal acak", showlegend=False)
        aksesibel.tampilkan_grafik(st, "g5", rapikan(fig, 340), width="stretch")
    with c2:
        st.metric("p-value plasebo", f"{p_acak:.2f}".replace(".", ","))
        st.markdown(
            f"Dari 1.000 kumpulan berisi {len(terpilih)} tanggal acak, "
            f"**{persen(np.mean(plasebo >= car_rata), 0, False)}** menghasilkan rata-rata CAR setinggi atau lebih tinggi "
            f"daripada tanggal perang sungguhan. "
            + ("Artinya hasil perang **tidak istimewa**: hari biasa pun sering seperti itu."
               if p_acak >= 0.05 else "Artinya pola di tanggal perang **jarang** muncul secara kebetulan.")
        )
        belajar("PLTR adalah saham yang sangat bergejolak (sering naik-turun 5% sehari). Karena itu, gerakan "
                "besar setelah satu perang belum tentu istimewa. Uji plasebo membandingkannya dengan hari-hari biasa.")

    unduh = terpilih.drop(columns=["id"]).assign(tanggal=lambda d: d["tanggal"].dt.date, hari_nol=lambda d: d["hari_nol"].dt.date)
    st.download_button("⬇️ Unduh hasil event study (CSV)", unduh.to_csv(index=False).encode("utf-8"),
                       file_name=f"event_study_{saham}_{patokan or 'mean'}.csv", mime="text/csv")

# ----------------------------------------------------------------------------
# 4d. INTENSITAS PERANG
# ----------------------------------------------------------------------------
with tab_intensitas:
    tampilkan_tip(LABEL_TAB[3])
    belajar("Event study hanya melihat tanggal tertentu. Di sini kita melihat setiap minggu: apakah minggu dengan "
            "lonjakan korban konflik juga minggu ketika saham naik lebih tinggi dari pasar? Kalau korelasinya di dalam "
            "pita abu-abu, hubungannya tidak bisa dibedakan dari kebetulan.")
    teater = st.multiselect("Teater konflik", intensitas.TEATER, default=[],
                            placeholder="Semua teater (dunia)", help="Kosongkan untuk korban seluruh dunia.")
    gab = intensitas.gabung_mingguan(konflik, harga_adj, saham, patokan, teater or None)
    lag = intensitas.korelasi_lag(gab)

    c1, c2 = st.columns([1.3, 1])
    with c1:
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(x=gab.index, y=gab["korban"], name="Korban per minggu", marker_color="#f87171", opacity=0.55,
                             hovertemplate="%{x|%d %b %Y}<br>%{y:,.0f} korban<extra></extra>"))
        s = harga_lebar[saham].resample("W-FRI").last().reindex(gab.index)
        fig.add_trace(go.Scatter(x=s.index, y=s, name=f"Harga {saham}", line=dict(color=WARNA_TICKER.get(saham, AMBER), width=2),
                                 hovertemplate="%{x|%d %b %Y}<br>$%{y:,.2f}<extra></extra>"), secondary_y=True)
        fig.update_yaxes(title_text="Korban", secondary_y=False)
        fig.update_yaxes(title_text="Harga (USD)", secondary_y=True, showgrid=False, rangemode="tozero",
                         tickprefix="$", tickformat=",.0f")
        fig.update_layout(title=f"Korban konflik ({', '.join(teater) if teater else 'dunia'}) vs {saham}")
        aksesibel.tampilkan_grafik(st, "g6", rapikan(fig, 420), width="stretch")
    with c2:
        fig = go.Figure()
        batas = float(lag["batas"].iloc[0])
        fig.add_hrect(y0=-batas, y1=batas, fillcolor="#4b5563", opacity=0.25, line_width=0)
        fig.add_trace(go.Bar(x=lag["lag"], y=lag["korelasi"],
                             marker_color=[AMBER if abs(r) > b else "#6b7280" for r, b in zip(lag["korelasi"], lag["batas"])],
                             hovertemplate="Lag %{x} minggu<br>r = %{y:.3f}<extra></extra>"))
        fig.update_xaxes(title_text="Lag (minggu); positif = return sesudah lonjakan", dtick=1)
        fig.update_yaxes(title_text="Korelasi", range=[-0.35, 0.35])
        fig.update_layout(title=f"Korelasi lonjakan korban vs return lebih {saham}", showlegend=False)
        aksesibel.tampilkan_grafik(st, "g7", rapikan(fig, 420), width="stretch")

    porsi_teater = intensitas.porsi_teater_tahunan(konflik)
    if not porsi_teater.empty:
        fig = go.Figure()
        for t in intensitas.TEATER:
            d = porsi_teater[porsi_teater["teater"] == t]
            if d.empty:
                continue
            fig.add_trace(go.Bar(x=d["tahun"].astype(str), y=d["persen"], name=t, marker_color=WARNA_TEATER[t],
                                 customdata=d["korban"],
                                 hovertemplate=t + " %{x}<br>%{y:.0f}% korban (%{customdata:,.0f})<extra></extra>"))
        fig.update_layout(barmode="stack", title="Dari mana korban konflik dunia datang, per tahun (% korban)",
                          yaxis=dict(title="% korban", range=[0, 100], ticksuffix="%"))
        aksesibel.tampilkan_grafik(st, "g8", rapikan(fig, 380, legenda_bawah=True), width="stretch")

    panas = intensitas.minggu_terpanas(gab)
    c1, c2 = st.columns([1, 1.3])
    with c1:
        st.markdown("##### Minggu 10% paling 'panas' vs minggu lainnya")
        st.dataframe(pd.DataFrame({
            "Kelompok": panas["kelompok"],
            "Minggu": panas["jumlah_minggu"],
            "Rata-rata return lebih": panas["rata_return_lebih"].map(persen),
            "Median": panas["median_return_lebih"].map(persen),
            "Porsi minggu naik": panas["porsi_naik"].map(lambda x: persen(x, 0, False)),
        }), hide_index=True, width="stretch")
        r0 = float(lag.loc[lag["lag"] == 0, "korelasi"].iloc[0])
        st.caption(f"Korelasi di minggu yang sama r = {r0:.3f}; batas kebetulan ±{batas:.3f}. "
                   f"'Return lebih' = return {saham} dikurangi return {patokan or '0'} di minggu yang sama.")
    with c2:
        fig = go.Figure(go.Scatter(
            x=gab["perubahan_log"], y=gab["return_lebih"] * 100, mode="markers",
            marker=dict(color=AMBER, size=6, opacity=0.55), text=[tanggal_id(t) for t in gab.index],
            hovertemplate="Minggu %{text}<br>Perubahan log korban %{x:.2f}<br>Return lebih %{y:.1f}%<extra></extra>"))
        fig.update_xaxes(title_text="Perubahan log korban dibanding minggu sebelumnya")
        fig.update_yaxes(title_text=f"Return lebih {saham} (%)")
        fig.update_layout(title="Setiap titik = satu minggu", showlegend=False)
        aksesibel.tampilkan_grafik(st, "g9", rapikan(fig, 360), width="stretch")

# ----------------------------------------------------------------------------
# 4e. PERTAHANAN ATAU TEKNOLOGI?
# ----------------------------------------------------------------------------
with tab_tech:
    tampilkan_tip(LABEL_TAB[4])
    belajar("Kalau Palantir benar-benar 'saham perang', harganya seharusnya bergerak bersama Lockheed Martin dan "
            "ETF pertahanan. Korelasi 1 = selalu bergerak searah, 0 = tidak ada hubungan.")
    c1, c2 = st.columns([1.4, 1])
    with c1:
        mulai = st.date_input("Mulai dari", value=harga_adj.index.min().date(),
                              min_value=harga_adj.index.min().date(), max_value=harga_adj.index.max().date())
        pilih = st.multiselect("Saham", list(TICKER), default=["PLTR", "ITA", "LMT", "QQQ", "SPY"])
        kin = intensitas.kinerja_relatif(harga_adj[pilih], mulai) if pilih else pd.DataFrame()
        fig = go.Figure()
        for t in pilih:
            fig.add_trace(go.Scatter(x=kin.index, y=kin[t], name=t, line=dict(color=WARNA_TICKER[t], width=2.5 if t == "PLTR" else 1.5),
                                     hovertemplate="%{x|%d %b %Y}<br>%{y:,.0f}<extra>" + t + "</extra>"))
        fig.update_yaxes(type="log", title_text="Nilai (awal = 100, skala log)",
                         tickvals=[25, 50, 100, 200, 500, 1000, 2000, 5000])
        fig.update_layout(title="Kinerja sejak tanggal mulai (termasuk dividen)")
        aksesibel.tampilkan_grafik(st, "g10", rapikan(fig, 430), width="stretch")
        if pilih:
            akhir = kin.iloc[-1].sort_values(ascending=False)
            st.caption(" · ".join(f"**{t}** {akhir[t] / 100:,.1f}x".replace(".", ",") for t in akhir.index))
            dd = intensitas.ringkasan_drawdown(harga_adj.loc[harga_adj.index >= pd.Timestamp(mulai), pilih])
            dd["tanggal_dasar"] = dd["tanggal_dasar"].map(tanggal_id)
            st.dataframe(dd, hide_index=True, width="stretch", column_config={
                "ticker": "Saham", "tanggal_dasar": "Titik terendah",
                "drawdown_maks": st.column_config.NumberColumn("Turun terdalam", format="%.1f%%"),
                "drawdown_kini": st.column_config.NumberColumn("Di bawah puncak sekarang", format="%.1f%%")})
            st.caption("Drawdown = jarak harga dari puncak tertinggi sebelumnya. Kenaikan besar sering datang "
                       "bersama jatuh yang dalam.")
    with c2:
        kor = ret[list(TICKER)].corr()
        fig = go.Figure(go.Heatmap(z=kor.values, x=kor.columns, y=kor.index, zmin=-1, zmax=1,
                                   colorscale=[[0, "#1e3a8a"], [0.5, "#111827"], [1, AMBER]],
                                   text=np.round(kor.values, 2), texttemplate="%{text:.2f}", textfont=dict(size=11), hovertemplate="%{y} × %{x}: %{z:.2f}<extra></extra>"))
        fig.update_layout(title="Korelasi return harian sejak IPO PLTR")
        fig.update_yaxes(autorange="reversed")
        aksesibel.tampilkan_grafik(st, "g11", rapikan(fig, 470), width="stretch")

    vol = intensitas.volatilitas_tahunan(ret[list(TICKER)])
    fig = go.Figure(go.Bar(x=vol.index, y=vol.values, marker_color=[WARNA_TICKER.get(t, AMBER) for t in vol.index],
                           text=[f"{v:.0f}%" for v in vol.values], textposition="outside", cliponaxis=False,
                           hovertemplate="%{x}: %{y:.1f}% per tahun<extra></extra>"))
    fig.update_yaxes(title_text="Volatilitas tahunan (%)")
    fig.update_layout(title="Seberapa liar tiap saham bergerak (simpangan baku return harian, disetahunkan)")
    aksesibel.tampilkan_grafik(st, "g12", rapikan(fig, 360), width="stretch")

    rt = intensitas.return_per_tahun(harga_adj[list(TICKER)])
    if not rt.empty:
        fig = go.Figure(go.Heatmap(
            z=rt.T.values, x=[str(t) for t in rt.index], y=list(rt.columns), zmid=0,
            colorscale=[[0, "#b91c1c"], [0.5, "#111827"], [1, "#15803d"]],
            text=np.round(rt.T.values, 0), texttemplate="%{text:.0f}%", textfont=dict(size=11),
            hovertemplate="%{y} %{x}: %{z:+.1f}%<extra></extra>", showscale=False))
        fig.update_yaxes(autorange="reversed")
        fig.update_layout(title="Return per tahun kalender (termasuk dividen; tahun berjalan belum penuh)")
        aksesibel.tampilkan_grafik(st, "g13", rapikan(fig, 60 + 34 * len(rt.columns)), width="stretch")

    kb = intensitas.korelasi_bergulir(ret, saham if saham != "ITA" else "PLTR", ("ITA", "LMT", "QQQ"), 120)
    fig = go.Figure()
    for t in kb.columns:
        fig.add_trace(go.Scatter(x=kb.index, y=kb[t], name=f"vs {t}", line=dict(color=WARNA_TICKER[t], width=2)))
    for _, ev in peristiwa_semua[peristiwa_semua["kategori"] == "perang_baru"].iterrows():
        if ev["tanggal"] >= kb.index.min():
            fig.add_vline(x=ev["tanggal"], line_dash="dot", line_color="#f87171", opacity=0.6)
    fig.update_yaxes(title_text="Korelasi 120 hari", range=[-0.3, 1])
    fig.update_layout(title=f"Korelasi bergulir {saham if saham != 'ITA' else 'PLTR'} dengan saham pertahanan dan teknologi "
                            "(garis merah = perang baru pecah)")
    aksesibel.tampilkan_grafik(st, "g14", rapikan(fig, 380), width="stretch")
    st.markdown(
        f"Sejak IPO, korelasi harian PLTR dengan **QQQ** {kor.loc['PLTR', 'QQQ']:.2f}, dengan **ITA** "
        f"{kor.loc['PLTR', 'ITA']:.2f}, dan dengan **Lockheed Martin** hanya {kor.loc['PLTR', 'LMT']:.2f}. "
        "Pasar memperlakukan Palantir sebagai saham software/AI, bukan kontraktor senjata, meskipun pelanggan "
        "terbesarnya adalah militer.".replace("0.", "0,")
    )

# ----------------------------------------------------------------------------
# 4f. DATA & SUMBER
# ----------------------------------------------------------------------------
with tab_data:
    tampilkan_tip(LABEL_TAB[5])
    st.markdown("##### Peristiwa perang yang diuji")
    tampil = peristiwa_semua.assign(tanggal=peristiwa_semua["tanggal"].dt.date)[
        ["tanggal", "peristiwa", "label_kategori", "kawasan", "keterangan", "sumber"]]
    st.dataframe(tampil.rename(columns={"label_kategori": "jenis"}), hide_index=True, width="stretch",
                 column_config={"sumber": st.column_config.LinkColumn("sumber", display_text="buka")})
    c1, c2, c3 = st.columns(3)
    c1.download_button("⬇️ peristiwa_perang.csv", peristiwa_semua.drop(columns=["label_kategori"]).to_csv(index=False).encode(),
                       "peristiwa_perang.csv", "text/csv")
    c2.download_button("⬇️ harga_saham.csv", harga.to_csv(index=False).encode(), "harga_saham.csv", "text/csv")
    c3.download_button("⬇️ konflik_harian.csv", konflik.to_csv(index=False).encode(), "konflik_harian.csv", "text/csv")
    st.download_button("📝 Unduh laporan Markdown", laporan.laporan_markdown(harga_lebar, peristiwa).encode("utf-8"),
                       "laporan_pltr_war_index.md", "text/markdown",
                       help="Kinerja relatif saham, drawdown terdalam, dan peristiwa per kategori dan kawasan dalam format Markdown.")
    with st.expander("📣 Teks ringkas untuk dibagikan"):
        st.caption("Satu paragraf (maks. 280 karakter) yang merangkum kinerja saham dan peristiwa yang diuji. Salin dari kotak di bawah.")
        st.code(laporan.teks_bagikan(harga_lebar, peristiwa), language=None)
    with st.expander("🩺 Cek kualitas data"):
        st.caption("Pemeriksaan otomatis: harga ganda atau ≤ 0, ticker di luar daftar, hari konflik yang terlewat, total korban yang "
                   "tidak cocok, peristiwa tanpa sumber. Baris berstatus *perhatian* perlu dicek sebelum angka dikutip.")
        st.dataframe(laporan.cek_kualitas(harga, konflik, peristiwa_semua), width="stretch", hide_index=True)

    st.markdown(f"""
| Data | Sumber | Isi | Pembaruan |
|---|---|---|---|
| Harga saham | [Yahoo Finance](https://finance.yahoo.com/quote/PLTR/) (chart API, tanpa key) | Harga harian {", ".join(TICKER)} sejak {tanggal_id(harga["tanggal"].min())} ({ribuan(len(harga))} baris) | Live + snapshot mingguan |
| Korban konflik | [UCDP GED 26.1 + Candidate](https://ucdp.uu.se/downloads/) (Universitas Uppsala) | Korban harian per teater konflik, {tanggal_id(konflik["tanggal"].min())} s/d {tanggal_id(konflik["tanggal"].max())} | GED tahunan, Candidate bulanan |
| Peristiwa perang | Kurasi manual, tiap baris bertautan ke sumber | {len(peristiwa_semua)} peristiwa: perang baru, eskalasi, serangan AS, gencatan senjata | Manual |
| Laporan keuangan PLTR | Kalender rilis publik, dicek dengan lonjakan volume | {len(laporan_keuangan)} tanggal rilis kuartalan | Manual |
""")
    st.caption("Catatan: peristiwa 2026 berasal dari pemberitaan yang masih berkembang; tanggalnya mengikuti sumber yang "
               "ditautkan. Korban UCDP 2026 adalah rilis awal dan biasanya bertambah saat revisi.")

# ----------------------------------------------------------------------------
# 4g. CARA KERJA
# ----------------------------------------------------------------------------
with tab_cara:
    tampilkan_tip(LABEL_TAB[6])
    # APA: cakupan dan umur setiap dataset. MENGAPA: rincian dari lencana 🕒 di sidebar.
    with st.expander("📅 Cakupan & kesegaran data"):
        st.caption("Tanggal terakhir tiap dataset dibanding hari ini. Status mengikuti jadwal pembaruan sumbernya: "
                   "🟢 sesuai jadwal, 🟡 mulai terlambat, 🔴 jauh lewat jadwal, ⚪ arsip yang memang tidak diperbarui.")
        st.dataframe(kesegaran.tabel_kesegaran(KESEGARAN), hide_index=True, width="stretch")
    # APA: kamus data per berkas dan kolom. MENGAPA: jenis, isi kosong, dan rentang tiap kolom kelihatan tanpa membuka
    # berkasnya; dokumen Markdown-nya bisa diunduh.
    with st.expander(kamus_data.JUDUL):
        st.caption(kamus_data.PENGANTAR)
        kamus = muat_kamus_data()
        if not kamus:
            st.info(kamus_data.TANPA_DATA)
        else:
            st.caption(kamus_data.teks_ringkasan(kamus))
            st.dataframe(pd.DataFrame(kamus_data.tabel_berkas(kamus)), hide_index=True, width="stretch")
            pilihan_kamus = st.selectbox("Berkas", [b.nama for b in kamus], key="kamus_berkas")
            berkas_kamus = next(b for b in kamus if b.nama == pilihan_kamus)
            st.dataframe(pd.DataFrame(kamus_data.tabel_kolom(berkas_kamus)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh kamus data (.md)", kamus_data.teks_markdown(kamus),
                               kamus_data.NAMA_BERKAS, "text/markdown", key="unduh_kamus")
    # APA: korelasi dua kolom angka. MENGAPA: "apakah X naik kalau Y naik?" sering dijawab dengan perasaan; dua ukuran yang
    # berdampingan plus diagram pencarnya menunjukkan kapan jawabannya kuat dan kapan hanya ditarik satu nilai ekstrem.
    with st.expander(korelasi.JUDUL):
        st.caption(korelasi.PENGANTAR)
        kr_tabel = muat_tabel_korelasi()
        if not kr_tabel:
            st.info(korelasi.TANPA_DATA)
        else:
            kr_nama = list(kr_tabel)
            kr_berkas = st.selectbox(
                "Berkas data", kr_nama, key="korelasi_berkas",
                index=kr_nama.index(korelasi.BERKAS_CONTOH) if korelasi.BERKAS_CONTOH in kr_nama else 0,
            )
            kr_df = kr_tabel[kr_berkas]
            kr_pasangan = korelasi.semua_pasangan(kr_df, korelasi.kolom_angka(kr_df))
            kr_opsi = [k.label for k in kr_pasangan]
            kr_contoh = " × ".join(korelasi.CONTOH)
            kr_pilihan = st.selectbox("Pasangan kolom (paling erat di atas)", kr_opsi, key="korelasi_pasangan",
                                      index=kr_opsi.index(kr_contoh) if kr_contoh in kr_opsi else 0)
            kr_hasil = kr_pasangan[kr_opsi.index(kr_pilihan)]
            st.caption(korelasi.teks_ringkasan(kr_hasil))
            aksesibel.tampilkan_grafik(st, "korelasi", korelasi.grafik(kr_df, kr_hasil, template=TEMPLATE),
                                       deskripsi=korelasi.deskripsi(kr_df, kr_hasil), width="stretch",
                                       key="grafik_korelasi")
            st.dataframe(pd.DataFrame(korelasi.tabel_pasangan(kr_pasangan)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua pasangan (.csv)", korelasi.csv_pasangan(kr_pasangan),
                               "korelasi_pasangan.csv", "text/csv", key="unduh_korelasi")
    # APA: sebaran satu kolom angka dan baris yang menyimpang. MENGAPA: satu nilai ekstrem cukup untuk menggeser rata-rata
    # dan skala grafik; median, kuartil, dan daftar pencilan menunjukkan baris mana yang perlu dicek lebih dulu.
    with st.expander(sebaran.JUDUL):
        st.caption(sebaran.PENGANTAR)
        sb_tabel = muat_tabel_sebaran()
        if not sb_tabel:
            st.info(sebaran.TANPA_DATA)
        else:
            sb_nama = list(sb_tabel)
            sb_berkas = st.selectbox(
                "Berkas data", sb_nama, key="sebaran_berkas",
                index=sb_nama.index(sebaran.BERKAS_CONTOH) if sebaran.BERKAS_CONTOH in sb_nama else 0,
            )
            sb_df = sb_tabel[sb_berkas]
            sb_opsi = sebaran.kolom_angka(sb_df)
            sb_awal = sebaran.kolom_bawaan(sb_df)
            sb_kiri, sb_kanan = st.columns(2)
            sb_kolom = sb_kiri.selectbox("Kolom angka", sb_opsi, key="sebaran_kolom",
                                         index=sb_opsi.index(sb_awal) if sb_awal in sb_opsi else 0)
            sb_pengali = sb_kanan.radio("Batas pencilan", sebaran.PILIHAN_PENGALI, horizontal=True,
                                        key="sebaran_pengali", format_func=sebaran.format_pengali)
            sb_hasil = sebaran.ringkas(sb_df, sb_kolom, sb_pengali)
            st.caption(sebaran.teks_ringkasan(sb_hasil))
            aksesibel.tampilkan_grafik(st, "sebaran", sebaran.grafik(sb_df, sb_hasil, template=TEMPLATE),
                                       width="stretch", key="grafik_sebaran")
            st.dataframe(pd.DataFrame(sebaran.tabel_statistik(sb_hasil)), hide_index=True, width="stretch")
            sb_luar = sebaran.pencilan(sb_df, sb_hasil)
            if sb_luar.empty:
                st.info(sebaran.TANPA_PENCILAN)
            else:
                st.dataframe(sb_luar, hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh baris pencilan (.csv)", sebaran.csv_pencilan(sb_df, sb_hasil),
                                   sebaran.nama_berkas_csv(sb_berkas, sb_hasil), "text/csv", key="unduh_pencilan")
    # APA: tabel silang dua kolom kategori. MENGAPA: "berapa per X per Y?" butuh dua sumbu sekaligus, dan di spreadsheet
    # ini berarti pivot table manual yang mudah salah; di sini jumlah di tepi selalu utuh walau kategorinya dilipat.
    with st.expander(tabel_silang.JUDUL):
        st.caption(tabel_silang.PENGANTAR)
        ts_tabel = muat_tabel_silang()
        if not ts_tabel:
            st.info(tabel_silang.TANPA_DATA)
        else:
            ts_nama = list(ts_tabel)
            ts_berkas = st.selectbox(
                "Berkas data", ts_nama, key="silang_berkas",
                index=ts_nama.index(tabel_silang.BERKAS_CONTOH) if tabel_silang.BERKAS_CONTOH in ts_nama else 0,
            )
            ts_df = ts_tabel[ts_berkas]
            ts_baris_awal, ts_kolom_awal, ts_ukuran_awal, ts_angka_awal = tabel_silang.bawaan(ts_df)
            ts_sumbu = tabel_silang.kolom_silang(ts_df)
            ts_kiri, ts_kanan = st.columns(2)
            ts_baris = ts_kiri.selectbox("Baris", ts_sumbu, key="silang_baris", index=ts_sumbu.index(ts_baris_awal))
            ts_opsi_kolom = [s for s in ts_sumbu if s != ts_baris]
            ts_kolom = ts_kanan.selectbox("Kolom", ts_opsi_kolom, key="silang_kolom",
                                          index=ts_opsi_kolom.index(ts_kolom_awal) if ts_kolom_awal in ts_opsi_kolom else 0)
            ts_opsi_ukuran = tabel_silang.ukuran_tersedia(ts_df)
            ts_ukuran = ts_kiri.selectbox("Isi sel", ts_opsi_ukuran, key="silang_ukuran",
                                          index=ts_opsi_ukuran.index(ts_ukuran_awal))
            ts_angka = None
            if ts_ukuran != tabel_silang.BARIS:
                ts_opsi_angka = tabel_silang.kolom_angka(ts_df)
                ts_angka = ts_kanan.selectbox("Kolom angka", ts_opsi_angka, key="silang_angka",
                                              index=ts_opsi_angka.index(ts_angka_awal) if ts_angka_awal in ts_opsi_angka else 0)
            ts_maks = st.radio("Kategori per sumbu", tabel_silang.PILIHAN_MAKS, horizontal=True, key="silang_maks",
                               index=tabel_silang.PILIHAN_MAKS.index(tabel_silang.MAKS_KATEGORI))
            ts_hasil = tabel_silang.hitung(ts_df, ts_baris, ts_kolom, ts_ukuran, ts_angka, ts_maks)
            st.caption(tabel_silang.teks_ringkasan(ts_hasil))
            ts_mode = st.radio("Tampilan", tabel_silang.tampilan_tersedia(ts_hasil), horizontal=True, key="silang_tampilan")
            st.dataframe(tabel_silang.tabel_teks(ts_hasil, ts_mode), hide_index=True, width="stretch")
            if ts_hasil.jumlah_data:
                aksesibel.tampilkan_grafik(st, "silang", tabel_silang.grafik(ts_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_silang")
            st.download_button("⬇️ Unduh tabel silang (.csv)", tabel_silang.csv_silang(ts_hasil, ts_mode),
                               tabel_silang.nama_berkas_csv(ts_berkas, ts_hasil, ts_mode), "text/csv", key="unduh_silang")
    # APA: saring baris satu berkas data dengan syarat per kolom. MENGAPA: "tunjukkan hanya baris yang ..." adalah langkah
    # pertama sebelum menghitung apa pun, dan hasilnya harus bisa dibawa pulang sebagai CSV, bukan hanya dilihat di layar.
    with st.expander(penyaring.JUDUL):
        st.caption(penyaring.PENGANTAR)
        ps_tabel = muat_tabel_penyaring()
        if not ps_tabel:
            st.info(penyaring.TANPA_DATA)
        else:
            ps_nama = list(ps_tabel)
            ps_berkas = st.selectbox(
                "Berkas data", ps_nama, key="saring_berkas",
                index=ps_nama.index(penyaring.BERKAS_CONTOH) if penyaring.BERKAS_CONTOH in ps_nama else 0,
            )
            ps_df = ps_tabel[ps_berkas]
            ps_jenis = penyaring.jenis_kolom(ps_df)
            ps_kolom = st.multiselect("Kolom yang disaring", list(ps_jenis), key="saring_kolom",
                                      placeholder="pilih satu kolom atau lebih")
            ps_syarat = []
            for ps_k in ps_kolom:
                ps_seri = ps_df[ps_k]
                if ps_jenis[ps_k] == penyaring.ANGKA:
                    ps_bawah, ps_atas = penyaring.rentang(ps_seri)
                    if penyaring.bulat(ps_seri):
                        ps_bawah, ps_atas = int(ps_bawah), int(ps_atas)
                    if ps_bawah == ps_atas:
                        st.caption(f"{ps_k}: semua nilainya {penyaring.format_angka(ps_bawah)}, tidak perlu disaring.")
                        continue
                    ps_pilih = st.slider(f"{ps_k} (angka)", ps_bawah, ps_atas, (ps_bawah, ps_atas),
                                         key=f"saring_nilai_{ps_k}")
                    ps_syarat.append(penyaring.syarat_rentang(ps_k, *ps_pilih))
                elif ps_jenis[ps_k] == penyaring.KATEGORI:
                    ps_pilih = st.multiselect(f"{ps_k} (kategori)", penyaring.pilihan(ps_seri),
                                              key=f"saring_nilai_{ps_k}", placeholder="semua nilai")
                    if ps_pilih:
                        ps_syarat.append(penyaring.syarat_pilihan(ps_k, ps_pilih))
                else:
                    ps_kata = st.text_input(f"{ps_k} (teks)", key=f"saring_nilai_{ps_k}", placeholder="potongan kata")
                    if ps_kata.strip():
                        ps_syarat.append(penyaring.syarat_teks(ps_k, ps_kata))
            ps_hasil = penyaring.terapkan(ps_df, ps_syarat)
            st.caption(penyaring.teks_ringkasan(len(ps_df), len(ps_hasil), ps_syarat))
            if ps_syarat:
                st.dataframe(pd.DataFrame(penyaring.tabel_syarat(ps_syarat)), hide_index=True, width="stretch")
            st.dataframe(penyaring.tabel_tampil(ps_hasil), hide_index=True, width="stretch")
            if len(ps_hasil) > penyaring.MAKS_TAMPIL:
                st.caption(f"Hanya {penyaring.MAKS_TAMPIL} baris pertama yang tampil; berkas unduhannya memuat semua baris.")
            st.download_button("⬇️ Unduh hasil saringan (.csv)", penyaring.csv_hasil(ps_hasil),
                               penyaring.nama_berkas_csv(ps_berkas, ps_syarat), "text/csv", key="unduh_saringan")
    # APA: seberapa terpusat satu ukuran di segelintir kategori. MENGAPA: klasemen menunjukkan siapa yang terbesar, tetapi
    # belum menjawab apakah yang terbesar itu menguasai semuanya; diagram Pareto dan HHI menjawabnya dengan angka.
    with st.expander(konsentrasi.JUDUL):
        st.caption(konsentrasi.PENGANTAR)
        ks_tabel = muat_tabel_klasemen()
        if not ks_tabel:
            st.info(konsentrasi.TANPA_DATA)
        else:
            ks_nama = list(ks_tabel)
            ks_berkas = st.selectbox(
                "Berkas data", ks_nama, key="konsentrasi_berkas",
                index=ks_nama.index(konsentrasi.BERKAS_CONTOH) if konsentrasi.BERKAS_CONTOH in ks_nama else 0,
            )
            ks_df = ks_tabel[ks_berkas]
            ks_kategori_awal, ks_ukuran_awal, ks_angka_awal = konsentrasi.bawaan(ks_df)
            ks_opsi_kategori = klasemen.kolom_kategori(ks_df)
            ks_opsi_ukuran = [u for u in konsentrasi.UKURAN if u in klasemen.ukuran_tersedia(ks_df)]
            ks_kiri, ks_kanan = st.columns(2)
            ks_kategori = ks_kiri.selectbox("Kolom kategori", ks_opsi_kategori, key="konsentrasi_kategori",
                                            index=ks_opsi_kategori.index(ks_kategori_awal))
            ks_ukuran = ks_kanan.selectbox("Ukuran", ks_opsi_ukuran, key="konsentrasi_ukuran",
                                           index=ks_opsi_ukuran.index(ks_ukuran_awal))
            ks_angka = None
            if ks_ukuran == konsentrasi.TOTAL:
                ks_opsi_angka = klasemen.kolom_angka(ks_df)
                ks_angka = st.selectbox("Kolom angka", ks_opsi_angka, key="konsentrasi_angka",
                                        index=ks_opsi_angka.index(ks_angka_awal) if ks_angka_awal in ks_opsi_angka else 0)
            ks_target = st.radio("Target pangsa kumulatif (%)", konsentrasi.PILIHAN_TARGET, horizontal=True,
                                 key="konsentrasi_target", index=konsentrasi.PILIHAN_TARGET.index(konsentrasi.TARGET))
            try:
                ks_hasil = konsentrasi.hitung(ks_df, ks_kategori, ks_ukuran, ks_angka, ks_target)
            except ValueError as e:
                st.info(f"Konsentrasi tidak bisa dihitung: {e}.")
            else:
                st.caption(konsentrasi.teks_ringkasan(ks_hasil))
                aksesibel.tampilkan_grafik(st, "konsentrasi", konsentrasi.grafik(ks_hasil, template=TEMPLATE),
                                           deskripsi=konsentrasi.deskripsi(ks_hasil), width="stretch",
                                           key="grafik_konsentrasi")
                st.dataframe(pd.DataFrame(konsentrasi.tabel_kunci(ks_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua kategori (.csv)", konsentrasi.csv_konsentrasi(ks_hasil),
                                   "konsentrasi.csv", "text/csv", key="unduh_konsentrasi")
    # APA: klasemen kategori menurut satu ukuran. MENGAPA: "siapa yang paling besar?" adalah pertanyaan pertama pada
    # tabel apa pun, dan jawabannya tidak boleh bergantung pada pengurutan manual di spreadsheet.
    with st.expander(klasemen.JUDUL):
        st.caption(klasemen.PENGANTAR)
        kl_tabel = muat_tabel_klasemen()
        if not kl_tabel:
            st.info(klasemen.TANPA_DATA)
        else:
            kl_nama = list(kl_tabel)
            kl_berkas = st.selectbox(
                "Berkas data", kl_nama, key="klasemen_berkas",
                index=kl_nama.index(klasemen.BERKAS_CONTOH) if klasemen.BERKAS_CONTOH in kl_nama else 0,
            )
            kl_df = kl_tabel[kl_berkas]
            kl_kategori_awal, kl_ukuran_awal, kl_angka_awal = klasemen.bawaan(kl_df)
            kl_opsi_kategori = klasemen.kolom_kategori(kl_df)
            kl_opsi_ukuran = klasemen.ukuran_tersedia(kl_df)
            kl_kiri, kl_kanan = st.columns(2)
            kl_kategori = kl_kiri.selectbox("Kolom kategori", kl_opsi_kategori, key="klasemen_kategori",
                                            index=kl_opsi_kategori.index(kl_kategori_awal))
            kl_ukuran = kl_kanan.selectbox("Ukuran", kl_opsi_ukuran, key="klasemen_ukuran",
                                           index=kl_opsi_ukuran.index(kl_ukuran_awal))
            kl_angka = None
            if kl_ukuran != klasemen.BARIS:
                kl_opsi_angka = klasemen.kolom_angka(kl_df)
                kl_angka = st.selectbox("Kolom angka", kl_opsi_angka, key="klasemen_angka",
                                        index=kl_opsi_angka.index(kl_angka_awal) if kl_angka_awal in kl_opsi_angka else 0)
            kl_kiri, kl_kanan = st.columns(2)
            kl_n = kl_kiri.radio("Tampilkan", klasemen.PILIHAN_N, horizontal=True, key="klasemen_n",
                                 index=klasemen.PILIHAN_N.index(klasemen.N_BAWAAN))
            kl_arah = kl_kanan.radio("Urutan", klasemen.ARAH, horizontal=True, key="klasemen_arah")
            kl_hasil = klasemen.susun(kl_df, kl_kategori, kl_ukuran, kl_angka, kl_n, kl_arah)
            st.caption(klasemen.teks_ringkasan(kl_hasil))
            if kl_hasil.baris:
                aksesibel.tampilkan_grafik(st, "klasemen", klasemen.grafik(kl_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_klasemen")
                st.dataframe(pd.DataFrame(klasemen.tabel_klasemen(kl_hasil)), hide_index=True, width="stretch")
    # APA: naik turunnya satu ukuran dari periode pertama sampai terakhir. MENGAPA: membandingkan dua periode bisa
    # menyesatkan kalau salah satunya kebetulan ekstrem; di sini kelihatan juga jeda data dan periode yang belum penuh.
    with st.expander(tren_periode.JUDUL):
        st.caption(tren_periode.PENGANTAR)
        tp_tabel = muat_tabel_periode()
        if not tp_tabel:
            st.info(tren_periode.TANPA_DATA)
        else:
            tp_nama = list(tp_tabel)
            tp_berkas = st.selectbox(
                "Berkas data", tp_nama, key="tren_berkas",
                index=tp_nama.index(tren_periode.BERKAS_CONTOH) if tren_periode.BERKAS_CONTOH in tp_nama else 0,
            )
            tp_df = tp_tabel[tp_berkas]
            tp_jenis = dua_periode.kolom_waktu(tp_df)
            tp_ukuran_awal, tp_angka_awal = tren_periode.bawaan(tp_df)
            tp_kiri, tp_kanan = st.columns(2)
            tp_waktu = tp_kiri.selectbox("Kolom waktu", list(tp_jenis), key="tren_waktu")
            tp_opsi_ukuran = tren_periode.ukuran_tersedia(tp_df)
            tp_ukuran = tp_kanan.selectbox("Ukuran", tp_opsi_ukuran, key="tren_ukuran",
                                           index=tp_opsi_ukuran.index(tp_ukuran_awal))
            tp_angka = None
            if tp_ukuran != tren_periode.BARIS:
                tp_opsi_angka = dua_periode.kolom_angka(tp_df)
                tp_angka = st.selectbox("Kolom angka", tp_opsi_angka, key="tren_angka",
                                        index=tp_opsi_angka.index(tp_angka_awal) if tp_angka_awal in tp_opsi_angka else 0)
            tp_kelompok, tp_isi = tren_periode.KELOMPOK_BAWAAN.get(tp_berkas, (tren_periode.SEMUA, None))
            tp_opsi_kelompok = [tren_periode.SEMUA, *klasemen.kolom_kategori(tp_df)]
            tp_kiri, tp_kanan = st.columns(2)
            tp_kelompok = tp_kiri.selectbox("Persempit menurut", tp_opsi_kelompok, key="tren_kelompok",
                                            index=tp_opsi_kelompok.index(tp_kelompok))
            if tp_kelompok != tren_periode.SEMUA:
                tp_opsi_isi = tren_periode.nilai_kelompok(tp_df, tp_kelompok)
                tp_isi = tp_kanan.selectbox("Hanya", tp_opsi_isi, key="tren_isi",
                                            index=tp_opsi_isi.index(tp_isi) if tp_isi in tp_opsi_isi else 0)
                tp_df = tren_periode.pilih_kelompok(tp_df, tp_kelompok, tp_isi)
            tp_satuan_awal = dua_periode.satuan_bawaan(dua_periode.ke_waktu(tp_df[tp_waktu], tp_jenis[tp_waktu]),
                                                       tp_jenis[tp_waktu])
            tp_opsi_satuan = tren_periode.satuan_tersedia(tp_jenis[tp_waktu])
            tp_kiri, tp_kanan = st.columns(2)
            tp_satuan = tp_kiri.radio("Satuan periode", tp_opsi_satuan, horizontal=True, key="tren_satuan",
                                      index=tp_opsi_satuan.index(tp_satuan_awal))
            tp_jendela = tp_kanan.radio("Rata-rata bergerak (periode)", tren_periode.PILIHAN_JENDELA, horizontal=True,
                                        key="tren_jendela", index=tren_periode.PILIHAN_JENDELA.index(tren_periode.JENDELA),
                                        help="1 berarti tanpa rata-rata bergerak")
            try:
                tp_hasil = tren_periode.susun(tp_df, tp_waktu, tp_satuan, tp_ukuran, tp_angka, tp_jendela)
            except ValueError as e:
                st.info(f"Tren tidak bisa dihitung: {e}.")
            else:
                st.caption(tren_periode.teks_ringkasan(tp_hasil))
                aksesibel.tampilkan_grafik(st, "tren_periode", tren_periode.grafik(tp_hasil, template=TEMPLATE),
                                           deskripsi=tren_periode.deskripsi(tp_hasil), width="stretch",
                                           key="grafik_tren_periode")
                st.dataframe(pd.DataFrame(tren_periode.tabel_tren(tp_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua periode (.csv)", tren_periode.csv_tren(tp_hasil),
                                   "tren_per_periode.csv", "text/csv", key="unduh_tren")
    # APA: dua periode dari satu berkas data berdampingan. MENGAPA: pertanyaan "dibanding periode sebelumnya naik
    # atau turun?" bisa dijawab langsung dari data yang ada, tanpa mengunduh dan mengolahnya di spreadsheet.
    with st.expander(dua_periode.JUDUL):
        st.caption(dua_periode.PENGANTAR)
        bp_tabel = muat_tabel_periode()
        if not bp_tabel:
            st.info(dua_periode.TANPA_DATA)
        else:
            bp_nama = list(bp_tabel)
            bp_berkas = st.selectbox(
                "Berkas data", bp_nama, key="periode_berkas",
                index=bp_nama.index(dua_periode.BERKAS_CONTOH) if dua_periode.BERKAS_CONTOH in bp_nama else 0,
            )
            bp_df = bp_tabel[bp_berkas]
            bp_jenis = dua_periode.kolom_waktu(bp_df)
            bp_kolom = st.selectbox("Kolom waktu", list(bp_jenis), key="periode_kolom")
            bp_waktu = dua_periode.ke_waktu(bp_df[bp_kolom], bp_jenis[bp_kolom])
            bp_satuan = st.radio(
                "Satuan periode", dua_periode.SATUAN, horizontal=True, key="periode_satuan",
                index=dua_periode.SATUAN.index(dua_periode.satuan_bawaan(bp_waktu, bp_jenis[bp_kolom])),
            )
            bp_daftar = dua_periode.daftar_periode(bp_waktu, bp_satuan)
            bp_bawaan = dua_periode.periode_bawaan(bp_daftar)
            if bp_bawaan is None:
                st.info(dua_periode.TANPA_DATA)
            else:
                bp_label = [p.label for p in bp_daftar]
                bp_kiri, bp_kanan = st.columns(2)
                bp_a = dua_periode.cari_periode(bp_daftar, bp_kiri.selectbox(
                    "Periode A", bp_label, index=bp_label.index(bp_bawaan[0].label), key="periode_a"))
                bp_b = dua_periode.cari_periode(bp_daftar, bp_kanan.selectbox(
                    "Periode B", bp_label, index=bp_label.index(bp_bawaan[1].label), key="periode_b"))
                bp_baris = dua_periode.bandingkan(bp_df, bp_kolom, bp_a, bp_b)
                st.caption(dua_periode.teks_ringkasan(bp_baris, bp_a.label, bp_b.label))
                st.dataframe(pd.DataFrame(dua_periode.tabel_banding(bp_baris, bp_a.label, bp_b.label)),
                             hide_index=True, width="stretch")
    # APA: satu kotak pencarian untuk semua berkas data. MENGAPA: pertanyaan "kata ini ada di berkas mana?" tidak perlu
    # membuka berkas satu per satu.
    with st.expander(pencarian.JUDUL):
        st.caption(pencarian.PENGANTAR)
        kata_cari = st.text_input("Kata kunci", placeholder=f"contoh: {pencarian.CONTOH}", key="cari_data")
        if kata_cari.strip():
            tabel_cari = muat_tabel_pencarian()
            hasil_cari = pencarian.cari(tabel_cari, kata_cari)
            (st.success if hasil_cari else st.info)(pencarian.teks_ringkasan(hasil_cari, kata_cari, len(tabel_cari)))
            if hasil_cari:
                st.dataframe(pd.DataFrame(pencarian.tabel_hasil(hasil_cari)), hide_index=True, width="stretch")
                for cocokan in hasil_cari:
                    st.markdown(pencarian.contoh_markdown(cocokan, kata_cari))
    with st.expander(cuplikan.JUDUL):
        st.caption(cuplikan.PENGANTAR)
        cuplikan_lama = cuplikan.muat_cuplikan()
        if cuplikan_lama is None:
            st.info(cuplikan.TANPA_CUPLIKAN)
        else:
            daftar_perubahan = cuplikan.bandingkan(cuplikan_lama, cuplikan.buat_cuplikan())
            pesan = st.warning if cuplikan.ada_perubahan(daftar_perubahan) else st.success
            pesan(cuplikan.teks_ringkasan(daftar_perubahan, cuplikan_lama.get("dibuat")))
            st.dataframe(pd.DataFrame(cuplikan.tabel_perubahan(daftar_perubahan)), hide_index=True, width="stretch")

    # APA: kolom dari satu berkas data ditambahkan ke berkas lain lewat kode yang sama. MENGAPA: datanya terpecah ke
    # beberapa berkas, dan menggabungkannya di spreadsheet mudah menghilangkan atau melipatgandakan baris diam-diam.
    with st.expander(gabung_berkas.JUDUL):
        st.caption(gabung_berkas.PENGANTAR)
        gb_nama = list(muat_tabel_cetak(paket_data.tanda_isi()))
        if len(gb_nama) < 2:
            st.info(gabung_berkas.TANPA_DATA)
        else:
            gb_atas_kiri, gb_atas_kanan = st.columns(2)
            gb_utama = gb_atas_kiri.selectbox("Berkas utama", gb_nama, key="gabung_utama",
                                              index=gb_nama.index(gabung_berkas.BERKAS_KIRI))
            gb_opsi = [n for n in gb_nama if n != gb_utama]
            gb_pelengkap = gb_atas_kanan.selectbox(
                "Berkas pelengkap", gb_opsi, key="gabung_pelengkap",
                index=gb_opsi.index(gabung_berkas.BERKAS_KANAN) if gabung_berkas.BERKAS_KANAN in gb_opsi else 0,
            )
            gb_saran = {k.label: k for k in saran_kunci_gabung(paket_data.tanda_isi(), gb_utama, gb_pelengkap)}
            if not gb_saran:
                st.info(gabung_berkas.TANPA_KUNCI)
            else:
                gb_kunci = gb_saran[st.selectbox("Kolom yang dicocokkan (utama = pelengkap)", list(gb_saran),
                                                 key="gabung_kunci")]
                gb_cara = st.radio("Baris yang disimpan", gabung_berkas.CARA, horizontal=True, key="gabung_cara")
                try:
                    gb_hasil, gb_csv = susun_gabungan(paket_data.tanda_isi(), gb_utama, gb_pelengkap, gb_kunci.kiri,
                                                      gb_kunci.kanan, gb_cara)
                except ValueError as e:
                    st.info(f"Kedua berkas tidak bisa digabung: {e}.")
                else:
                    st.caption(gabung_berkas.teks_ringkasan(gb_hasil))
                    st.dataframe(gb_hasil.tabel.head(gabung_berkas.MAKS_TAMPIL), hide_index=True, width="stretch")
                    st.download_button("⬇️ Unduh hasil gabungan (.csv)", gb_csv,
                                       gabung_berkas.nama_berkas_csv(gb_utama, gb_pelengkap), "text/csv",
                                       key="unduh_gabungan")

    # APA: satu berkas data sebagai halaman HTML A4 yang siap dicetak. MENGAPA: mencetak aplikasinya langsung ikut
    # membawa menu dan tombol, dan tabelnya terpotong di tepi layar.
    with st.expander(halaman_cetak.JUDUL):
        st.caption(halaman_cetak.PENGANTAR)
        tabel_cetak = muat_tabel_cetak(paket_data.tanda_isi())
        if not tabel_cetak:
            st.info(halaman_cetak.TANPA_DATA)
        else:
            hc_nama = list(tabel_cetak)
            hc_berkas = st.selectbox(
                "Berkas data", hc_nama, key="cetak_berkas",
                index=hc_nama.index(halaman_cetak.BERKAS_CONTOH) if halaman_cetak.BERKAS_CONTOH in hc_nama else 0,
            )
            hc_df = tabel_cetak[hc_berkas]
            hc_kolom = st.multiselect("Kolom yang dicetak", list(hc_df.columns), halaman_cetak.kolom_bawaan(hc_df),
                                      key="cetak_kolom")
            hc_baris = st.radio("Baris pertama yang dicetak", halaman_cetak.PILIHAN_BARIS, horizontal=True,
                                index=halaman_cetak.PILIHAN_BARIS.index(halaman_cetak.BARIS_BAWAAN), key="cetak_baris")
            try:
                hc_cetak = halaman_cetak.siapkan(hc_df, hc_kolom, hc_baris)
            except ValueError as e:
                st.info(f"Halaman belum bisa dibuat: {e}.")
            else:
                st.caption(halaman_cetak.teks_ringkasan(hc_df, hc_cetak))
                st.download_button("⬇️ Unduh halaman cetak (.html)",
                                   susun_halaman_cetak(paket_data.tanda_isi(), hc_berkas, tuple(hc_kolom), hc_baris,
                                                       sitasi.hari_ini()),
                                   halaman_cetak.nama_berkas_html(hc_berkas), "text/html", key="unduh_cetak")

    # APA: semua berkas tabel di data/ dalam satu buku kerja Excel, satu lembar per berkas plus lembar Daftar isi.
    # MENGAPA: banyak orang lebih nyaman mengolah angka di spreadsheet daripada membuka belasan CSV satu per satu.
    with st.expander(ekspor_excel.JUDUL):
        st.caption(ekspor_excel.PENGANTAR)
        daftar_excel, buku_excel = muat_ekspor_excel(paket_data.tanda_isi())
        st.caption(ekspor_excel.teks_ringkasan(daftar_excel))
        if daftar_excel:
            st.dataframe(ekspor_excel.tabel_daftar(daftar_excel), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua tabel (.xlsx)", buku_excel, ekspor_excel.nama_berkas_excel(),
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="unduh_excel")

    # APA: semua berkas data plus kamus, sumber, sitasi, dan lisensi dalam satu ZIP. MENGAPA: orang yang ingin
    # mengolah ulang angkanya cukup mengunduh sekali, lalu bisa mengecek keasliannya lewat MANIFEST.csv.
    with st.expander(paket_data.JUDUL):
        st.caption(paket_data.PENGANTAR)
        isi_paket, zip_paket = muat_paket_data(paket_data.tanda_isi())
        st.caption(paket_data.teks_ringkasan(isi_paket))
        st.dataframe(pd.DataFrame(paket_data.tabel_isi(isi_paket)), hide_index=True, width="stretch")
        if isi_paket:
            st.download_button("⬇️ Unduh paket data (.zip)", zip_paket, paket_data.nama_berkas_zip(), "application/zip",
                               key="unduh_paket_data")

    # APA: glosarium yang bisa dicari. MENGAPA: banyak singkatan teknis; pembaca baru bisa langsung mencari artinya.
    with st.expander(sitasi.JUDUL):
        st.markdown(sitasi.PENGANTAR)
        gaya_sitasi = st.radio("Gaya kutipan", sitasi.GAYA, horizontal=True, key="gaya_sitasi")
        tanggal_akses = sitasi.hari_ini()
        st.code(sitasi.sitasi_proyek(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.markdown("**Sumber data asli**")
        st.dataframe(pd.DataFrame(sitasi.tabel_sumber()), hide_index=True, width="stretch",
                     column_config={"Tautan": st.column_config.LinkColumn("Tautan")})
        st.code(sitasi.sitasi_sumber(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.download_button("⬇️ Unduh semua kutipan (.bib)", sitasi.berkas_bib(tanggal_akses),
                           sitasi.nama_berkas_bib(), "application/x-bibtex", key="unduh_bib")
    with st.expander("💡 Semua tips"):
        st.caption("Tips yang sama tampil bergiliran di atas setiap tab, satu per hari.")
        st.markdown(panduan.tips_markdown(LABEL_TAB))
    with st.expander("📖 Glosarium istilah"):
        kueri_istilah = st.text_input("Cari istilah", placeholder="contoh: CAR", key="cari_istilah")
        hasil_istilah = glosarium.cari_istilah(kueri_istilah)
        if not hasil_istilah:
            st.caption("Istilah tidak ditemukan. Coba kata lain.")
        for istilah, arti in hasil_istilah:
            st.markdown(f"**{istilah}**: {arti}")

    st.markdown(f"""
#### Alur analisis

1. **Harga** 8 ticker diambil dari Yahoo Finance. Return harian dihitung dari *adjusted close* (sudah memperhitungkan dividen).
2. **Hari 0** setiap peristiwa = hari bursa pertama pada atau setelah tanggalnya. Perang yang pecah di akhir pekan baru
   tercermin hari Senin.
3. **Market model.** Pada 120 hari bursa sebelum peristiwa (hari {sp.JENDELA_ESTIMASI[0]} s/d {sp.JENDELA_ESTIMASI[1]}),
   dicari garis lurus `R_saham = α + β × R_patokan` dengan regresi OLS. Jeda 10 hari sebelum hari 0 memastikan
   kabar awal perang tidak ikut "mengajari" model.
4. **Abnormal return** di jendela peristiwa = return asli − (α + β × return patokan hari itu). Dijumlahkan menjadi **CAR**.
5. **Uji t** per peristiwa: `t = CAR / (σ × √L)`, dengan σ simpangan baku residual di jendela estimasi dan L panjang jendela.
6. **Uji plasebo.** CAR dihitung untuk setiap hari bursa yang mungkin, lalu 1.000 kali diambil {len(terpilih)} hari acak dan
   dirata-rata. Distribusi ini menjawab: seberapa sering hari biasa menghasilkan rata-rata seekstrem perang sungguhan?
7. **Intensitas konflik.** Korban UCDP dijumlah per minggu (Jumat ke Jumat), diubah menjadi perubahan log, lalu
   dikorelasikan dengan return lebih saham pada lag −4 s/d +4 minggu.

#### Keterbatasan yang perlu diingat

- **Peristiwa bertumpuk.** Beberapa peristiwa jatuh berdekatan (misalnya serangan AS ke Iran 22 Juni 2025 dan gencatan
  senjata dua hari kemudian), sehingga jendelanya saling menimpa.
- **Laporan keuangan dan berita perusahaan.** PLTR sering melonjak 20-30% setelah laporan_keuangan kuartalan atau kontrak besar.
  Gunakan opsi "Buang peristiwa yang bertabrakan dengan laporan_keuangan keuangan" di sidebar.
- **Pasar bisa tahu duluan.** Invasi Ukraina sudah diperingatkan berminggu-minggu sebelumnya. Sebagian reaksi bisa
  terjadi sebelum hari 0, jadi coba geser jendela ke −10.
- **Pemilihan peristiwa itu subjektif.** Daftar ini dikurasi; semua sumbernya bisa diperiksa di tab *Data & sources*.
- **Korelasi bukan sebab-akibat.** Bahkan CAR yang signifikan belum membuktikan perang *menyebabkan* kenaikan.

Penjelasan langkah demi langkah ada di [docs/BELAJAR.md](https://github.com/Avalon2222/pltr-war-index/blob/main/docs/BELAJAR.md).
""")
