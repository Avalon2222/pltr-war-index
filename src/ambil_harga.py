"""
ambil_harga.py - Mengunduh harga saham harian dari Yahoo Finance.

Yang diambil:
  PLTR  Palantir Technologies (bintang utama, IPO 30 September 2020)
  SPY   S&P 500 ETF, patokan "pasar secara umum"
  QQQ   Nasdaq-100 ETF, patokan saham teknologi
  ITA   iShares U.S. Aerospace & Defense ETF, sekeranjang saham pertahanan
  LMT, NOC, RTX, GD  kontraktor pertahanan klasik untuk pembanding

Yahoo Finance gratis dan tidak butuh API key. Kolom `adj_close` sudah
memperhitungkan dividen dan stock split, jadi return dihitung dari kolom itu.

Cara pakai dari terminal (memperbarui data/harga_saham.csv):
    python -m src.ambil_harga
"""

from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

URL_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
# Yahoo menolak request tanpa User-Agent yang mirip browser.
HEADER = {"User-Agent": "Mozilla/5.0 (pltr-war-index)"}
PATH_CSV = Path(__file__).resolve().parent.parent / "data" / "harga_saham.csv"

TICKER = {
    "PLTR": "Palantir",
    "SPY": "S&P 500 (SPY)",
    "QQQ": "Nasdaq-100 (QQQ)",
    "ITA": "ETF pertahanan (ITA)",
    "LMT": "Lockheed Martin",
    "NOC": "Northrop Grumman",
    "RTX": "RTX (Raytheon)",
    "GD": "General Dynamics",
}
MULAI = "2020-09-30"  # hari pertama PLTR diperdagangkan


def _ke_unix(tanggal: str) -> int:
    dt = datetime.strptime(tanggal, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


def _sepanjang(nilai: list | None, n: int) -> list:
    """Samakan panjang kolom kutipan Yahoo dengan daftar timestamp; yang kurang diisi None."""
    nilai = list(nilai or [])
    return (nilai + [None] * n)[:n]


def ambil_satu(ticker: str, mulai: str = MULAI) -> pd.DataFrame:
    """Harga harian satu ticker. Kolom: tanggal, ticker, close, adj_close, volume."""
    params = {
        "interval": "1d",
        "period1": _ke_unix(mulai),
        "period2": int(datetime.now(tz=timezone.utc).timestamp()),
        "events": "div,split",
    }
    r = requests.get(URL_YAHOO.format(ticker=ticker), params=params, headers=HEADER, timeout=30)
    r.raise_for_status()
    hasil = r.json()["chart"]["result"][0]
    ind = hasil["indicators"]
    waktu = hasil["timestamp"]
    kutipan = ind["quote"][0]
    # Sebagian ticker (indeks, sebagian ETF) tidak punya blok "adjclose"; pakai close apa adanya.
    adj = (ind.get("adjclose") or [{}])[0].get("adjclose") or kutipan["close"]
    df = pd.DataFrame(
        {
            # Timestamp Yahoo = jam buka bursa New York; tanggal lokalnya yang dipakai.
            "tanggal": pd.to_datetime(waktu, unit="s", utc=True)
            .tz_convert("America/New_York")
            .tz_localize(None)
            .normalize(),
            "ticker": ticker,
            # Kolom kutipan yang kurang panjang (candle terakhir belum punya volume) dulu membuat
            # DataFrame gagal dibuat dan seluruh unduhan live jatuh ke snapshot; sisanya diisi kosong.
            "close": _sepanjang(kutipan.get("close"), len(waktu)),
            "adj_close": _sepanjang(adj, len(waktu)),
            "volume": _sepanjang(kutipan.get("volume"), len(waktu)),
        }
    )
    df = df.dropna(subset=["adj_close"]).drop_duplicates("tanggal", keep="last")
    df["close"] = df["close"].astype(float).round(4)
    df["adj_close"] = df["adj_close"].astype(float).round(4)
    df["volume"] = df["volume"].fillna(0).astype("int64")
    return df.sort_values("tanggal").reset_index(drop=True)


def ambil_semua(tickers: list[str] | None = None, jeda: float = 1.0) -> pd.DataFrame:
    """Unduh semua ticker lalu gabungkan dalam format panjang (satu baris per tanggal x ticker)."""
    potongan = []
    for t in tickers or list(TICKER):
        potongan.append(ambil_satu(t))
        time.sleep(jeda)
    return pd.concat(potongan, ignore_index=True)


def perbarui_csv(path: Path = PATH_CSV) -> pd.DataFrame:
    """Unduh ulang semua ticker lalu timpa CSV snapshot.

    Kalau ada ticker yang kembali kosong (Yahoo sedang bermasalah), CSV lama tidak ditimpa:
    snapshot setengah jadi akan membuat studi peristiwa diam-diam kehilangan pembanding.
    """
    df = ambil_semua()
    kosong = sorted(set(TICKER) - set(df.loc[df["adj_close"].notna(), "ticker"]))
    if kosong:
        raise RuntimeError(f"Ticker tanpa data: {kosong}. CSV lama tidak ditimpa.")
    df.to_csv(path, index=False, date_format="%Y-%m-%d")
    return df


if __name__ == "__main__":
    data = perbarui_csv()
    print(f"OK: {len(data)} baris disimpan ke {PATH_CSV}")
    print(data.groupby("ticker")["tanggal"].agg(["min", "max", "count"]).to_string())
