"""Read the raw sources into tidy monthly tables.

* ONS MM23 (consumer price indices): CPI indices and annual weights for the 11 food and
  non-alcoholic beverage classes and their aggregates
* World Bank Pink Sheet: monthly commodity prices in US dollars
* Bank of England: monthly average sterling exchange rates (XUMAUSS = US$ per £, XUMAERS = € per £)
* ONS KAB9: average weekly earnings, whole economy, total pay (£)
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .config import AGGREGATES, AWE, CATEGORIES, FX, MM23, WB, WB_COLUMNS


def _mm23() -> pd.DataFrame:
    m = pd.read_csv(MM23, header=None, low_memory=False)
    m.columns = m.iloc[0].astype(str).str.strip()
    return m


def _codes() -> dict[str, str]:
    out = {k: v[0] for k, v in CATEGORIES.items()}
    out.update({k: v[0] for k, v in AGGREGATES.items()})
    return out


def _find(columns: pd.Index, prefix: str, code: str) -> str:
    """MM23 titles are inconsistent ('01.1.1 : BREAD' vs '01.1.8:SUGAR'); match on prefix + code."""
    escaped = code.replace(".", r"\.")
    pat = rf"^{prefix}\s*{escaped}\s*:"
    hits = [c for c in columns if pd.Series([c]).str.contains(pat, case=False, regex=True).iloc[0]]
    if len(hits) != 1:
        raise KeyError(f"{prefix} {code}: {hits}")
    return hits[0]


def load_cpi() -> pd.DataFrame:
    """Monthly CPI indices (2015=100), columns = category keys."""
    m = _mm23()
    lab = m.iloc[:, 0].astype(str)
    mon = m[lab.str.match(r"^\d{4} [A-Z]{3}$")]
    idx = pd.to_datetime(mon.iloc[:, 0], format="%Y %b")
    out = {}
    for key, code in _codes().items():
        col = _find(m.columns, "CPI INDEX", code)
        out[key] = pd.to_numeric(mon[col], errors="coerce").to_numpy()
    df = pd.DataFrame(out, index=pd.DatetimeIndex(idx, name="month")).sort_index()
    return df.dropna(how="all")


def load_weights() -> pd.DataFrame:
    """Annual CPI weights (parts per 1000 of the whole CPI), rows = year."""
    m = _mm23()
    lab = m.iloc[:, 0].astype(str)
    yr = m[lab.str.match(r"^\d{4}$")]
    out = {}
    for key, code in _codes().items():
        col = _find(m.columns, "CPI WEIGHTS", code)
        out[key] = pd.to_numeric(yr[col], errors="coerce").to_numpy()
    return pd.DataFrame(out, index=pd.Index(yr.iloc[:, 0].astype(int), name="year")).dropna(how="all")


def load_commodities() -> pd.DataFrame:
    """World Bank monthly prices, nominal US$, columns = short names."""
    raw = pd.read_excel(WB, sheet_name="Monthly Prices", header=None)
    header = raw.iloc[4]
    data = raw.iloc[6:].copy()
    data.columns = header
    data = data[data.iloc[:, 0].astype(str).str.match(r"^\d{4}M\d{2}$")]
    idx = pd.to_datetime(data.iloc[:, 0].astype(str), format="%YM%m")
    out = {}
    for src, short in WB_COLUMNS.items():
        out[short] = pd.to_numeric(data[src].replace({"…": np.nan, "..": np.nan}), errors="coerce").to_numpy()
    return pd.DataFrame(out, index=pd.DatetimeIndex(idx, name="month"))


def load_fx() -> pd.DataFrame:
    fx = pd.read_csv(FX)
    fx["month"] = pd.to_datetime(fx["DATE"], format="%d %b %Y").dt.to_period("M").dt.to_timestamp()
    return fx.set_index("month")[["XUMAUSS", "XUMAERS"]].rename(columns={"XUMAUSS": "usd_per_gbp", "XUMAERS": "eur_per_gbp"})


def load_awe() -> pd.Series:
    j = json.loads(AWE.read_text())
    s = pd.Series({pd.to_datetime(r["date"], format="%Y %b"): float(r["value"]) for r in j["months"]}, name="awe")
    s.index.name = "month"
    return s.sort_index()
