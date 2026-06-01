import numpy as np
import pandas as pd
from .config import EXCEL_FILE, SHEET_NAME, OUTPUT_DIR


def load_raw(path=EXCEL_FILE, sheet_name=SHEET_NAME):
    df = pd.read_excel(path, sheet_name=sheet_name)
    df.columns = [str(c).strip().lower() for c in df.columns]
    rename = {
        "brent_oil_usd_bbl": "brent",
        "global_ip_oecd_yoy_pct": "gip_yoy",
        "vnd_usd_avg": "vndusd",
        "transport_cpi": "tcpi",
        "vietnam_iip": "iip",
        "headline_cpi": "cpi",
    }
    df = df.rename(columns=rename)
    # period like 2000-M01
    if "period" in df.columns:
        yy = df["period"].astype(str).str.slice(0, 4).astype(float).astype("Int64")
        mm = df["period"].astype(str).str.extract(r"M(\d{2})")[0].astype(float).astype("Int64")
        df["date"] = pd.to_datetime({"year": yy, "month": mm, "day": 1})
    else:
        df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").set_index("date")
    df.index = pd.PeriodIndex(df.index, freq="M").to_timestamp()
    return df


def add_transformations(df):
    out = df.copy()
    for v in ["brent", "vndusd", "tcpi", "iip", "neer", "reer", "cpi"]:
        if v in out.columns:
            out[f"ln_{v}"] = np.where(out[v] > 0, np.log(out[v]), np.nan)
            out[f"dln_{v}"] = 100 * out[f"ln_{v}"].diff()
            out[f"yln_{v}"] = 100 * (out[f"ln_{v}"] - out[f"ln_{v}"].shift(12))
    out = out.rename(columns={
        "dln_brent": "doil",
        "dln_vndusd": "dvndusd",
        "dln_tcpi": "dtcpi",
        "dln_iip": "diip",
        "dln_neer": "dneer",
        "dln_reer": "dreer",
        "dln_cpi": "inf",
        "yln_brent": "yoil",
        "yln_vndusd": "yvndusd",
        "yln_tcpi": "ytcpi",
        "yln_iip": "yiip",
        "yln_neer": "yneer",
        "yln_reer": "yreer",
        "yln_cpi": "yinf",
    })
    out["month"] = out.index.month
    for m in range(2, 13):
        out[f"m_{m}"] = (out["month"] == m).astype(int)
    return out


def prepare_data(path=EXCEL_FILE):
    raw = load_raw(path)
    clean = add_transformations(raw)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUTPUT_DIR / "clean_vietnam_recursive.csv")
    audit_cols = [c for c in ["brent", "gip_yoy", "tcpi", "neer", "reer", "cpi", "doil", "dneer", "dreer", "dtcpi", "inf", "yoil", "yneer", "yreer", "ytcpi", "yinf"] if c in clean.columns]
    audit = clean[audit_cols].agg(["count", "mean", "std", "min", "max"]).T
    audit.to_csv(OUTPUT_DIR / "data_audit_recursive.csv")
    return clean, audit


def make_model_frame(df, variables, seasonal=True):
    cols = list(variables)
    exog_cols = []
    if seasonal:
        exog_cols = [f"m_{m}" for m in range(2, 13)]
        cols += exog_cols
    model = df[cols].dropna().copy()
    y = model[list(variables)]
    x = model[exog_cols] if seasonal else None
    return y, x
