"""
Sensitivity analysis for the "control risk is pervasive" claim.

ControlRisk = max(CCI-A, GLR, PBS, MIS_observed) hits 1.0 for ~87% of proxies.
But two axes can be 1.0 by DEFINITION, not by independent evidence:
  - EOA always has CCI-A = 1.0 (single key).
  - A proxy whose ONLY detectable privilege domain is "Upgrade" gets PBS = 1.0
    automatically (the controller trivially holds 100% of the 1 detected domain).

So a fraction of ControlRisk = 1.0 is structural. This script recomputes the
ControlRisk = 1.0 share under progressively stricter rules to see how much of
the "pervasiveness" survives:

  base          : as-is (max of all observed axes)
  drop_1dom_pbs : PBS treated as missing when n_detectable_domains < 2
  drop_pbs      : PBS dropped entirely
  drop_ccia     : CCI-A dropped entirely (removes definitional EOA=1)
  drop_both     : drop single-domain PBS AND CCI-A

If ControlRisk = 1.0 stays high (say > ~60%) even under drop_both, the
pervasiveness claim is robust to definitional inflation.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "tables"


def main():
    rm = pd.read_parquet(PROC / "risk_metrics.parquet")
    pbs = pd.read_parquet(PROC / "pbs.parquet")[["proxy_address", "n_detectable_domains"]]
    rm = rm.merge(pbs, on="proxy_address", how="left", suffixes=("", "_pbs"))
    ndom = rm.get("n_detectable_domains_pbs", rm.get("n_detectable_domains"))

    n = len(rm)
    axes_all = ["cci_a", "glr", "pbs", "mis_observed"]

    def cr_share(drop_cols=(), pbs_needs_2dom=False):
        cols = {}
        for a in axes_all:
            if a in drop_cols:
                continue
            s = rm[a].copy()
            if a == "pbs" and pbs_needs_2dom:
                s = s.where(ndom >= 2, np.nan)  # PBS missing when <2 domains
            cols[a] = s
        M = pd.DataFrame(cols)
        cr = M.max(axis=1, skipna=True)
        obs = cr.notna()
        eq1 = (cr >= 0.999) & obs
        return int(eq1.sum()), int(obs.sum()), float(eq1.sum() / n * 100), \
            float(eq1.sum() / obs.sum() * 100) if obs.sum() else float("nan")

    rows = []
    for name, kw in [
        ("base", {}),
        ("drop_1dom_pbs", {"pbs_needs_2dom": True}),
        ("drop_pbs", {"drop_cols": ("pbs",)}),
        ("drop_ccia", {"drop_cols": ("cci_a",)}),
        ("drop_both", {"drop_cols": ("cci_a",), "pbs_needs_2dom": True}),
    ]:
        c, o, pct_all, pct_obs = cr_share(**kw)
        rows.append({
            "rule": name,
            "control_risk_eq1_n": c,
            "observed_n": o,
            "pct_of_total_39628": round(pct_all, 1),
            "pct_of_observed": round(pct_obs, 1),
            "pct_of_full_pop_46811": round(c / 46811 * 100, 1),
        })
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "table_i_controlrisk_sensitivity.csv", index=False)
    print("=== ControlRisk=1.0 under stricter rules ===")
    for r in rows:
        print(f"[{r['rule']:14s}] CR=1: {r['control_risk_eq1_n']:6d} "
              f"= {r['pct_of_total_39628']:.1f}% of 39,628 "
              f"| {r['pct_of_observed']:.1f}% of observed "
              f"| {r['pct_of_full_pop_46811']:.1f}% of 46,811")
    print("\nWrote table_i_controlrisk_sensitivity.csv")


if __name__ == "__main__":
    main()
