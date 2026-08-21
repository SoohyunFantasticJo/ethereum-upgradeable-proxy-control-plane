"""
Generate ALL paper tables (A-G + coverage) as tidy CSVs from the processed
parquet data, in one run. Fixes the appendix inconsistency (every table the
document references now has a matching CSV) and gives exact, reproducible
values to correct the document.

Outputs to outputs/tables/:
  table_a_proxy_types.csv            - proxy type distribution (N=46,811)
  table_b_controller_types.csv       - controller type distribution (N=33,592)
  table_c_activity_by_controller_type.csv - activity/exposure by controller (all 5 rows incl DAO)
  table_d_pbs_distribution.csv       - PBS summary + attribution method counts
  table_e_concentration_complete.csv - MCE concentration (complete)
  table_e_concentration_lower_bound.csv - MCE concentration (lower_bound)
  table_f_upgrade_risk.csv           - upgrade frequency + interface_break + unverified rates
  table_g_risk_overlap.csv           - EOA single-key + full privileges + risky upgrade overlap
  table_domain_prevalence.csv        - privilege-domain prevalence (supporting)
  risk_metric_data_coverage.csv      - per-metric coverage

Table C and E are also (re)written here so all tables come from one consistent
run. Concentration math matches src.metrics.risk_metrics exactly.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "tables"
OUT.mkdir(parents=True, exist_ok=True)


def _gini(values: np.ndarray) -> float:
    v = np.sort(values[~np.isnan(values)])
    n = len(v)
    if n == 0 or v.sum() == 0:
        return float("nan")
    return float((2 * np.sum((np.arange(1, n + 1)) * v) / (n * np.sum(v))) - (n + 1) / n)


def _nakamoto(shares_desc: np.ndarray, frac: float) -> int:
    """Min number of top entities whose cumulative share exceeds `frac`.
    Matches src.metrics.risk_metrics exactly: (cumsum < frac).sum() + 1."""
    cum = np.cumsum(shares_desc)
    return int((cum < frac).sum() + 1)


def _concentration(per_controller_mce: pd.Series, label: str) -> dict:
    vals = per_controller_mce.values.astype(float)
    total = vals.sum()
    shares = np.sort(vals / total)[::-1]  # descending
    hhi = float(np.sum(shares ** 2))
    return {
        "label": label,
        "n_controllers": int(len(vals)),
        "HHI": hhi,
        "Gini": _gini(vals),
        "Nakamoto_33": _nakamoto(shares, 0.33),
        "Nakamoto_50": _nakamoto(shares, 0.50),
        "top_1_share": float(shares[:1].sum()),
        "top_5_share": float(shares[:5].sum()),
        "top_10_share": float(shares[:10].sum()),
        "top_20_share": float(shares[:20].sum()),
    }


def table_a():
    df = pd.read_parquet(PROC / "proxies.parquet")
    vc = df["proxy_type"].value_counts()
    out = pd.DataFrame({
        "proxy_type": vc.index,
        "n_proxies": vc.values,
        "pct": (vc.values / len(df) * 100).round(2),
    })
    out.to_csv(OUT / "table_a_proxy_types.csv", index=False)
    print(f"  table_a: {len(df):,} proxies, {len(out)} types")
    return out


def table_b():
    df = pd.read_parquet(PROC / "controllers.parquet")
    vc = df["controller_type"].value_counts()
    out = pd.DataFrame({
        "controller_type": vc.index,
        "n_proxies": vc.values,
        "pct": (vc.values / len(df) * 100).round(2),
    })
    out.to_csv(OUT / "table_b_controller_types.csv", index=False)
    gov = df["controller_type"].isin(["Safe", "Timelock", "DAO/Governor"]).mean() * 100
    print(f"  table_b: {len(df):,} controllers, governance={gov:.2f}%")
    return out


def table_c(rm: pd.DataFrame):
    order = ["EOA", "Contract/Other", "Safe", "Timelock", "DAO/Governor"]
    rows = []
    for ct in order:
        g = rm[rm["controller_type"] == ct]
        if len(g) == 0:
            continue
        rows.append({
            "controller_type": ct,
            "n_proxies": len(g),
            "tx_count_median": g["tx_count"].median(),
            "tx_count_q1": g["tx_count"].quantile(0.25),
            "tx_count_q3": g["tx_count"].quantile(0.75),
            "unique_callers_median": g["unique_callers"].median(),
            "exposure_base_median": g["exposure_base"].median(),
            "cci_a_median": g["cci_a"].median(),
            "mce_complete_median": g["mce_complete"].median(),
            "mce_lower_bound_median": g["mce_lower_bound"].median(),
            "complete_case_n": int(g["mce_complete"].notna().sum()),
        })
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "table_c_activity_by_controller_type.csv", index=False)
    print(f"  table_c: {len(out)} controller types (incl DAO/Governor)")
    return out


def table_d():
    df = pd.read_parquet(PROC / "pbs.parquet")
    pbs = df["pbs"].dropna()
    summary = {
        "n_proxies": int(len(df)),
        "pbs_mean": float(pbs.mean()),
        "pbs_median": float(pbs.median()),
        "pbs_std": float(pbs.std()),
        "pbs_eq_1_count": int((pbs >= 0.999).sum()),
        "pbs_eq_1_pct": float((pbs >= 0.999).mean() * 100),
        "single_owner_match_count": int((df["attribution_method"] == "single_owner_match").sum()),
        "definitional_upgrade_only_count": int((df["attribution_method"] == "definitional_upgrade_only").sum()),
    }
    # domain-threshold sensitivity: PBS=1 is definitional when only 1 domain
    # is detectable, so report PBS=1 share restricted to >=2 and >=3 domains.
    dd = "n_detectable_domains"
    for thr in (2, 3):
        sub = df[df[dd] >= thr]
        summary[f"pbs_eq_1_domains_ge{thr}_count"] = int((sub["pbs"] >= 0.999).sum())
        summary[f"pbs_eq_1_domains_ge{thr}_total"] = int(len(sub))
        summary[f"pbs_eq_1_domains_ge{thr}_pct"] = float((sub["pbs"] >= 0.999).mean() * 100)
    # single_owner_match domain distribution
    som = df[df["attribution_method"] == "single_owner_match"]
    summary["som_mean_domains"] = float(som[dd].mean())
    summary["som_domains_ge2_pct"] = float((som[dd] >= 2).mean() * 100)
    summary["som_domains_ge3_pct"] = float((som[dd] >= 3).mean() * 100)
    pd.DataFrame([summary]).to_csv(OUT / "table_d_pbs_distribution.csv", index=False)
    print(f"  table_d: PBS median={summary['pbs_median']:.2f}, "
          f"PBS=1.0 {summary['pbs_eq_1_pct']:.1f}% "
          f"(domains>=2: {summary['pbs_eq_1_domains_ge2_pct']:.1f}%)")
    return summary


def table_e(rm: pd.DataFrame):
    for label, col in [("lower_bound", "mce_lower_bound"), ("complete", "mce_complete")]:
        g = rm.dropna(subset=[col, "controller_address"])
        per = g.groupby("controller_address")[col].sum()
        rec = _concentration(per, label)
        pd.DataFrame([rec]).to_csv(OUT / f"table_e_concentration_{label}.csv", index=False)
        print(f"  table_e [{label}]: Gini={rec['Gini']:.4f}, "
              f"Nakamoto_50={rec['Nakamoto_50']}, n={rec['n_controllers']:,}")


def table_f(rm: pd.DataFrame):
    upg = pd.read_parquet(PROC / "upgrades.parquet")
    mc = pd.read_parquet(PROC / "mis_components.parquet")
    ib = mc["interface_break"].dropna()
    uv = mc["unverified_new_impl"].dropna()
    out = pd.DataFrame([{
        "upgrade_count_median_all_history": float(upg["upgrade_count"].median()),
        "proxies_with_history": int(len(upg)),
        "proxies_upgraded_2plus": int((upg["upgrade_count"] >= 2).sum()),
        "proxies_upgraded_5plus": int((upg["upgrade_count"] >= 5).sum()),
        "abidiff_analyzed_n": int(len(mc)),
        "interface_break_judgable_n": int(ib.notna().sum()),
        "interface_break_count": int((ib == 1.0).sum()),
        "interface_break_pct": float(ib.mean() * 100),
        "unverified_new_impl_count": int((uv == 1.0).sum()),
        "unverified_new_impl_pct": float(uv.mean() * 100),
    }])
    out.to_csv(OUT / "table_f_upgrade_risk.csv", index=False)
    print(f"  table_f: interface_break={out['interface_break_pct'][0]:.1f}%, "
          f"unverified={out['unverified_new_impl_pct'][0]:.1f}%")
    return out


def table_g(rm: pd.DataFrame):
    eoa = rm[rm["controller_type"] == "EOA"].copy()
    high_pbs = eoa["pbs"] >= 0.99
    risky = (eoa["interface_break"] == 1.0) | (eoa["unverified_new_impl"] == 1.0)
    out = pd.DataFrame([{
        "eoa_controlled_n": int(len(eoa)),
        "eoa_full_privileges_n": int(high_pbs.sum()),
        "eoa_full_privileges_pct": float(high_pbs.mean() * 100),
        "eoa_full_priv_and_risky_upgrade_n": int((high_pbs & risky).sum()),
        "control_risk_observed_n": int(rm["control_risk_observed"].notna().sum()),
        "control_risk_eq_1_n": int((rm["control_risk_observed"] >= 0.999).sum()),
        "control_risk_eq_1_pct": float((rm["control_risk_observed"] >= 0.999).mean() * 100),
        "control_risk_eq_1_pct_of_observed": float(
            (rm["control_risk_observed"] >= 0.999).sum()
            / rm["control_risk_observed"].notna().sum() * 100),
    }])
    out.to_csv(OUT / "table_g_risk_overlap.csv", index=False)
    print(f"  table_g: EOA full-priv {out['eoa_full_privileges_n'][0]:,} "
          f"({out['eoa_full_privileges_pct'][0]:.0f}%), "
          f"worst-case {out['eoa_full_priv_and_risky_upgrade_n'][0]:,}")
    return out


def table_domains():
    df = pd.read_parquet(PROC / "privilege_domains.parquet")
    avail = df[df["abi_available"] == True]
    DOMAINS = ["Upgrade", "Ownership_Role", "Treasury", "Mint_Burn",
               "Pause", "Fee_Parameter", "Oracle", "Bridge_Message"]
    rows = []
    for dom in DOMAINS:
        cnt = avail["domains"].apply(
            lambda d: dom in (json.loads(d) if isinstance(d, str) else (d or []))
        ).sum()
        rows.append({"domain": dom, "count": int(cnt),
                     "pct_of_abi_available": round(cnt / len(avail) * 100, 1)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "table_domain_prevalence.csv", index=False)
    print(f"  table_domains: {len(avail):,} ABI-available proxies")
    return out


def coverage(rm: pd.DataFrame):
    metrics = ["act", "cci_a", "glr", "pbs", "mis_observed", "exposure_base",
               "control_risk_complete", "mce_complete", "mce_lower_bound"]
    rows = []
    for m in metrics:
        if m in rm.columns:
            obs = int(rm[m].notna().sum())
            rows.append({"metric": m, "observed_n": obs, "total_n": len(rm),
                         "coverage_rate": round(obs / len(rm), 4)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "risk_metric_data_coverage.csv", index=False)
    print(f"  coverage: {len(out)} metrics")
    return out


def main():
    print("Generating all tables ->", OUT)
    rm = pd.read_parquet(PROC / "risk_metrics.parquet")
    table_a()
    table_b()
    table_c(rm)
    table_d()
    table_e(rm)
    table_f(rm)
    table_g(rm)
    table_domains()
    coverage(rm)
    print("Done. All tables written to outputs/tables/")


if __name__ == "__main__":
    main()
