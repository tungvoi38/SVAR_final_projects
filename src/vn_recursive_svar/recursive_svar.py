import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.api import VAR
from statsmodels.stats.diagnostic import acorr_ljungbox


def fit_var(y, lag=2, exog=None, trend="c"):
    model = VAR(y, exog=exog)
    res = model.fit(maxlags=lag, ic=None, trend=trend)
    return res


def lag_selection(y, maxlags=6, exog=None):
    model = VAR(y, exog=exog)
    sel = model.select_order(maxlags=maxlags, trend="c")
    out = pd.DataFrame({
        "criterion": ["aic", "bic", "hqic", "fpe"],
        "selected_lag": [sel.aic, sel.bic, sel.hqic, sel.fpe]
    })
    return out, sel


def stability_table(res):
    roots = np.asarray(res.roots)
    # statsmodels roots are inverse roots; stable if abs(root) > 1.
    return pd.DataFrame({
        "root": roots.astype(str),
        "modulus": np.abs(roots),
        "stable_condition_abs_root_gt_1": np.abs(roots) > 1,
    })


def residual_diagnostics(res, lags=12):
    rows = []
    resid = pd.DataFrame(res.resid, columns=res.names, index=res.model.endog_names if False else None)
    # reconstruct residual DF safely
    resid = pd.DataFrame(res.resid, columns=res.names)
    for col in resid.columns:
        x = resid[col].dropna().to_numpy()
        jb = stats.jarque_bera(x)
        lb = acorr_ljungbox(x, lags=[lags], return_df=True)
        rows.append({
            "variable": col,
            "jarque_bera_stat": float(jb.statistic),
            "jarque_bera_pvalue": float(jb.pvalue),
            f"ljungbox_{lags}_stat": float(lb["lb_stat"].iloc[0]),
            f"ljungbox_{lags}_pvalue": float(lb["lb_pvalue"].iloc[0]),
            "skew": float(stats.skew(x, bias=False)),
            "kurtosis": float(stats.kurtosis(x, fisher=False, bias=False)),
        })
    return pd.DataFrame(rows)


def recursive_irf_long(res, steps=36):
    """Manual recursive/Cholesky IRF from fitted VAR results.

    Returns long DataFrame with sirf and csirf.
    Rows are structural shocks ordered like res.names.
    One shock is one standard-deviation Cholesky shock.
    """
    names = list(res.names)
    sigma = np.asarray(res.sigma_u)
    P = np.linalg.cholesky(sigma)
    ma = res.ma_rep(maxn=steps)  # shape steps+1, k, k
    records = []
    cs = np.zeros_like(P)
    for h in range(steps + 1):
        sirf = ma[h] @ P
        cs = cs + sirf
        for i, response in enumerate(names):
            for j, impulse in enumerate(names):
                records.append({"irftype": "sirf", "step": h, "impulse": impulse, "response": response, "value": sirf[i, j]})
                records.append({"irftype": "csirf", "step": h, "impulse": impulse, "response": response, "value": cs[i, j]})
    return pd.DataFrame(records), pd.DataFrame(P, index=names, columns=names)


def gppt_from_irf(irf_long, impulse, transport_response, cpi_response, horizons=(6, 12, 24, 36)):
    cs = irf_long[irf_long["irftype"].eq("csirf")]
    t = cs[(cs["impulse"].eq(impulse)) & (cs["response"].eq(transport_response))][["step", "value"]].rename(columns={"value": "transport_csirf"})
    c = cs[(cs["impulse"].eq(impulse)) & (cs["response"].eq(cpi_response))][["step", "value"]].rename(columns={"value": "cpi_csirf"})
    out = t.merge(c, on="step", how="inner")
    out["gppt"] = out["cpi_csirf"] / out["transport_csirf"].replace(0, np.nan)
    out = out[out["step"].isin(horizons)].copy()
    out.insert(0, "impulse", impulse)
    return out


def build_gppt_table(irf_long, model_type="monthly", fx_var="dneer", horizons=(6, 12, 24, 36)):
    if model_type == "monthly":
        oil, transport, cpi = "doil", "dtcpi", "inf"
    else:
        oil, transport, cpi = "yoil", "ytcpi", "yinf"
    parts = [gppt_from_irf(irf_long, oil, transport, cpi, horizons)]
    if fx_var in set(irf_long["impulse"]):
        parts.append(gppt_from_irf(irf_long, fx_var, transport, cpi, horizons))
    return pd.concat(parts, ignore_index=True)


def forecast_baseline(res, steps=24, exog_future=None):
    y_last = res.endog[-res.k_ar:]
    fc = res.forecast(y_last, steps=steps, exog_future=exog_future)
    return pd.DataFrame(fc, columns=res.names)


def scenario_from_irf(baseline, irf_long, impulse, shock_size=1.0):
    """Scenario = baseline + shock_size * response to one structural shock at forecast origin."""
    out = baseline.copy()
    sirf = irf_long[(irf_long["irftype"].eq("sirf")) & (irf_long["impulse"].eq(impulse))]
    for col in out.columns:
        vals = sirf[sirf["response"].eq(col)].sort_values("step")["value"].to_numpy()
        n = min(len(vals), len(out))
        out.loc[out.index[:n], col] = out.loc[out.index[:n], col].to_numpy() + shock_size * vals[:n]
    return out
