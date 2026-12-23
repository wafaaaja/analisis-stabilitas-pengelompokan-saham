"""Unduh harga saham BEI dari Yahoo Finance dan bentuk return log harian.

Jalankan dari direktori repositori:
    python code/unduh_data_yahoo_finance.py

Catatan: hasil unduhan dapat berubah karena pembaruan/koreksi data oleh penyedia.
File dataset yang disertakan dalam repositori adalah snapshot yang digunakan
untuk analisis penelitian ini.
"""
from pathlib import Path
import yfinance as yf
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "data_return_saham_nyata.xlsx"

TICKERS = [
    "BBCA", "BBRI", "BMRI", "BBNI", "TLKM", "ASII", "UNVR", "ICBP", "INDF", "KLBF", "GGRM", "HMSP",
    "ADRO", "PTBA", "ITMG", "ANTM", "INCO", "MDKA", "SMGR", "INTP", "UNTR", "AKRA", "CPIN", "JPFA",
    "EXCL", "PGAS", "MIKA", "ERAA", "AMRT", "MAPI", "ACES", "BSDE", "CTRA", "PWON", "JSMR", "TOWR",
]

prices = yf.download(
    [ticker + ".JK" for ticker in TICKERS],
    start="2023-12-01",
    end="2026-12-23",  # end eksklusif menurut parameter yfinance
    auto_adjust=True,
)["Close"]

print("Diminta:", len(TICKERS), "| Berhasil diunduh:", prices.shape[1])
prices = prices.loc[:, prices.isna().mean() < 0.05].ffill().dropna()
returns = np.log(prices / prices.shift(1)).dropna()

print("Ukuran return (hari, saham):", returns.shape)
if len(returns):
    print("Periode:", returns.index[0].date(), "sampai", returns.index[-1].date())
print("Saham yang dipakai:", list(returns.columns))

returns.to_excel(OUT, sheet_name="return_harian")
print("Dataset tersimpan:", OUT)
