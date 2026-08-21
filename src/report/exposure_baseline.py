"""
Disentangle whether MCE concentration reflects CONTROL RISK or merely ACTIVITY.

Because ControlRisk = 1.0 for ~87% of proxies, MCE = Exposure x ControlRisk is
close to Exposure for most rows. So a high MCE Gini might just be the Gini of
activity (tx/callers), not of control concentration. This script reports:

  1. Concentration (Gini/HHI/Nakamoto) of Exposure ALONE, aggregated per
     controller, vs MCE — if they're nearly identical, MCE concentration is
     driven by activity, not control risk.
  2. Spearman rank correlation between per-controller Exposure and MCE.
  3. Sensitivity: ControlRisk computed as mean / geometric-mean of the axes
     instead of max, then MCE concentration recomputed. If concentration is
     stable across aggregation choices, the finding is robust to the metric
     definition (not just to missingness).

Writes outputs/tables/table_h_exposure_baseline.csv.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


def _spearman(x, y):
    """Spearman rank correlation without scipy."""
    xr = pd.Series(x).rank().values
    yr = pd.Series(y).rank().values
    if len(xr) < 2:
        return float("nan")
    return float(np.corrcoef(xr, yr)[0, 1])

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "tables"
OUT.mkdir(parents=True, exist_ok=True)


def _gini(v):
    v = np.sort(v[~np.isnan(v)])
    n = len(v)
    if n == 0 or v.sum() == 0:
        return float("nan")
    return float((2 * np.sum((np.arange(1, n + 1)) * v) / (n * v.sum())) - (n + 1) / n)


def _conc(per):
    vals = per.values.astype(float)
    total = vals.sum()
    shares = np.sort(vals / total)[::-1]
    cum = np.cumsum(shares)
    return {
        "n_controllers": len(vals),
        "Gini": _gini(vals),
        "HHI": float(np.sum(shares ** 2)),
        "Nakamoto_33": int((cum < 0.33).sum() + 1),
        "Nakamoto_50": int((cum < 0.50).sum() + 1),
        "top_1_share": float(shares[:1].sum()),
        "top_10_share": float(shares[:10].sum()),
    }


def main():
    rm = pd.read_parquet(PROC / "risk_metrics.parquet")
    g = rm.dropna(subset=["controller_address", "exposure_base"]).copy()

    # per-controller aggregates
    exp_per = g.groupby("controller_address")["exposure_base"].sum()
    mce_per = g.dropna(subset=["mce_lower_bound"]).groupby("controller_address")["mce_lower_bound"].sum()

    rows = []
    rows.append({"measure": "exposure_only", **_conc(exp_per)})
    rows.append({"measure": "mce_lower_bound", **_conc(mce_per)})

    # Spearman between per-controller exposure and MCE (aligned)
    joined = pd.concat([exp_per.rename("exp"), mce_per.rename("mce")], axis=1).dropna()
    rho = _spearman(joined["exp"].values, joined["mce"].values)
    print(f"Spearman(exposure, MCE) per controller: rho={rho:.4f} (n={len(joined):,})")

    # Sensitivity: ControlRisk as mean / geomean of observed axes (instead of max)
    axes = ["cci_a", "glr", "pbs", "mis_observed"]
    A = g[axes]
    mean_cr = A.mean(axis=1, skipna=True)
    # geometric mean over observed (non-na, >0) axes
    def geomean(row):
        vals = [v for v in row if pd.notna(v) and v > 0]
        if not vals:
            return np.nan
        return float(np.exp(np.mean(np.log(vals))))
    geo_cr = A.apply(geomean, axis=1)

    for name, cr in [("mce_mean_axes", mean_cr), ("mce_geomean_axes", geo_cr)]:
        mce_alt = g["exposure_base"] * cr
        per = pd.Series(mce_alt.values, index=g["controller_address"].values)
        per = per.dropna().groupby(level=0).sum()
        rows.append({"measure": name, **_conc(per)})

    out = pd.DataFrame(rows)
    out["spearman_exp_mce"] = rho
    out.to_csv(OUT / "table_h_exposure_baseline.csv", index=False)

    print("\n=== concentration by measure ===")
    for r in rows:
        print(f"[{r['measure']:18s}] Gini={r['Gini']:.4f} "
              f"Nakamoto_50={r['Nakamoto_50']:5d} top_1={r['top_1_share']*100:.2f}%")
    print("\nWrote table_h_exposure_baseline.csv")


if __name__ == "__main__":
    main()
