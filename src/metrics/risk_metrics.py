"""
Phase 4: Risk metric computation, following the research plan's exact definitions.

Hard rules from the spec (do NOT violate):
  1. No arbitrary risk score per controller_type.
  2. Unknown/Opaque is never auto-mapped to high or zero risk.
  3. Missing values are never silently filled with 0.
  4. complete MCE vs lower-bound MCE are kept separate.
  5. Concentration is computed per controller_ADDRESS, not per type.

With only proxies/controllers/activity available, the observable risk
component is CCI-A alone. GLR/PBS/MIS are NaN (their inputs do not exist yet),
so:
  - control_risk_complete = NaN for everyone (needs all 4 components)
  - control_risk_observed = CCI-A (the only observed component)
  - mce_lower_bound = E * CCI-A   (lower bound, clearly labelled)
  - mce_complete    = NaN
"""
from __future__ import annotations

import os
from math import log1p
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
OUT_TABLES = ROOT / "outputs" / "tables"
OUT_TABLES.mkdir(parents=True, exist_ok=True)


def compute_act(row) -> float:
    """Minimum independent entities required to execute an upgrade.
    Returns NaN where the spec forbids guessing (Contract/Other, Unknown,
    Timelock/DAO without threshold info)."""
    ct = row["controller_type"]
    if ct == "EOA":
        return 1.0
    if ct == "Safe":
        thr = row.get("safe_threshold")
        return float(thr) if pd.notna(thr) else np.nan
    # Timelock: ACT is the multisig threshold ABOVE the timelock, which we have
    # not resolved. delay belongs to GLR, not ACT. So ACT is unknown here.
    if ct == "Timelock":
        return np.nan
    if ct == "DAO/Governor":
        return np.nan  # voting threshold entity count not resolved
    # Contract/Other, Unknown, anything else
    return np.nan


def glr_from_delay(delay_hours: float) -> float:
    if pd.isna(delay_hours):
        return np.nan
    return 1.0 - min(log1p(delay_hours) / log1p(168), 1.0)


def main():
    proxies = pd.read_parquet(PROC / "proxies.parquet")
    controllers = pd.read_parquet(PROC / "controllers.parquet")
    activity = pd.read_parquet(PROC / "activity.parquet")

    for df in (proxies, controllers):
        df["proxy_address"] = df["proxy_address"].str.lower()
    activity["contract_address"] = activity["contract_address"].str.lower()

    # base: controllers joined with proxy_type and activity
    df = controllers.merge(
        proxies[["proxy_address", "proxy_type"]], on="proxy_address", how="left"
    ).merge(
        activity.rename(columns={"contract_address": "proxy_address"})[
            ["proxy_address", "tx_count", "unique_callers"]
        ],
        on="proxy_address", how="left",
    )

    # --- ACT, CCI-A ---
    df["act"] = df.apply(compute_act, axis=1)
    df["cci_a"] = 1.0 / df["act"]  # NaN propagates where act is NaN

    # --- GLR: use observed timelock delay where resolver captured it. ---
    # Only Timelock controllers have a confirmed enforced delay. For everyone
    # else delay is NOT confirmed-absent, just unobserved -> NaN (spec: do not
    # assume 0 for unconfirmed timelocks).
    if "timelock_delay_hours" in df.columns:
        df["delay_hours"] = df["timelock_delay_hours"]
    else:
        df["delay_hours"] = np.nan
    df["glr"] = df["delay_hours"].apply(glr_from_delay)

    # --- PBS: from privilege-domain attribution if available. ---
    pbs_path = PROC / "pbs.parquet"
    if pbs_path.exists():
        pbs_df = pd.read_parquet(pbs_path)
        pbs_df["proxy_address"] = pbs_df["proxy_address"].str.lower()
        df = df.merge(
            pbs_df[["proxy_address", "pbs", "n_detectable_domains",
                    "n_controlled_domains", "attribution_method"]],
            on="proxy_address", how="left",
        )
    else:
        df["pbs"] = np.nan

    # --- MIS: from upgrade history if available. ---
    # MIS_observed = max over observed components. Right now only
    # upgrade_frequency_percentile is computable; interface_break / storage_risk
    # / unverified_new_impl need ABI/source analysis -> NaN (not 0).
    upg_path = PROC / "upgrades.parquet"
    if upg_path.exists():
        upg = pd.read_parquet(upg_path)
        upg["proxy_address"] = upg["proxy_address"].str.lower()
        # active span in years (from first upgrade to dataset end)
        end_ts = pd.Timestamp(os.environ.get("END_DATE", "2026-06-11"), tz="UTC")
        first = pd.to_datetime(upg["first_upgrade_ts"], utc=True)
        active_years = ((end_ts - first).dt.total_seconds() / (365.25 * 24 * 3600)).clip(lower=1e-6)
        upg["upgrade_frequency"] = upg["upgrade_count"] / active_years
        # percentile rank across the analyzable population
        upg["upgrade_frequency_percentile"] = upg["upgrade_frequency"].rank(method="average", pct=True)
        df = df.merge(
            upg[["proxy_address", "upgrade_count", "upgrade_frequency",
                 "upgrade_frequency_percentile"]],
            on="proxy_address", how="left",
        )
        # MIS components: upgrade_frequency_percentile always; interface_break
        # and unverified_new_impl from ABI-diff if available; storage_risk needs
        # storage-layout analysis -> NaN (not guessed).
        mis_comp_path = PROC / "mis_components.parquet"
        if mis_comp_path.exists():
            mc = pd.read_parquet(mis_comp_path)
            mc["proxy_address"] = mc["proxy_address"].str.lower()
            df = df.merge(
                mc[["proxy_address", "interface_break", "unverified_new_impl"]],
                on="proxy_address", how="left",
            )
        else:
            df["interface_break"] = np.nan
            df["unverified_new_impl"] = np.nan
        df["storage_risk"] = np.nan
        mis_cols = ["upgrade_frequency_percentile", "interface_break",
                    "storage_risk", "unverified_new_impl"]
        df["mis_observed"] = df[mis_cols].max(axis=1, skipna=True)
        # complete only if all 4 MIS components observed (storage_risk never) ->
        # mis_complete stays NaN; mis_observed is the usable signal.
        all_mis = df[mis_cols].notna().sum(axis=1) == 4
        df["mis_complete"] = np.where(all_mis, df[mis_cols].max(axis=1), np.nan)
    else:
        df["upgrade_count"] = np.nan
        df["mis_observed"] = np.nan
        df["mis_complete"] = np.nan

    # --- Exposure base E = log1p(tx_count)+log1p(unique_callers) ---
    # Distinguish "no activity" (0) from "not collected" (NaN). activity.parquet
    # only contains proxies with >=1 tx, so a missing join = not in active set.
    # For proxies absent from activity, exposure is unknown -> NaN, not 0.
    have_act = df["tx_count"].notna() & df["unique_callers"].notna()
    df["exposure_base"] = np.where(
        have_act,
        np.log1p(df["tx_count"].fillna(0)) + np.log1p(df["unique_callers"].fillna(0)),
        np.nan,
    )

    # --- Control risk: observed (lower bound) vs complete ---
    # ControlRisk = max(applicable axes). The four axes are NOT all applicable
    # to every controller type: CCI-A needs an entity threshold (EOA/Safe),
    # GLR needs an enforced timelock delay (Timelock). For an EOA, GLR is N/A,
    # not "missing"; for a Timelock, CCI-A is N/A. MIS and PBS apply to all.
    # So "complete" = every APPLICABLE axis observed (N/A axes excluded from the
    # denominator), never silently filling N/A or missing with 0.
    risk_cols = ["cci_a", "glr", "pbs", "mis_observed"]
    risk_mat = df[risk_cols]
    df["risk_component_count"] = risk_mat.notna().sum(axis=1)
    df["risk_component_coverage"] = df["risk_component_count"] / 4.0
    # observed = max over non-missing; if none observed -> NaN
    df["control_risk_observed"] = risk_mat.max(axis=1, skipna=True)
    df.loc[df["risk_component_count"] == 0, "control_risk_observed"] = np.nan

    # applicable-axis set per controller type
    APPLICABLE = {
        "EOA":            ["cci_a", "pbs", "mis_observed"],
        "Safe":           ["cci_a", "pbs", "mis_observed"],
        "Timelock":       ["glr", "pbs", "mis_observed"],
        "DAO/Governor":   ["pbs", "mis_observed"],
        "Contract/Other": ["pbs", "mis_observed"],
    }

    def complete_risk(row):
        axes = APPLICABLE.get(row["controller_type"])
        if not axes:
            return np.nan
        vals = [row[a] for a in axes]
        if any(pd.isna(v) for v in vals):
            return np.nan  # an applicable axis is unobserved -> not complete
        return max(vals)

    df["control_risk_complete"] = df.apply(complete_risk, axis=1)
    # how many applicable axes are actually observed (for reporting)
    def applicable_observed(row):
        axes = APPLICABLE.get(row["controller_type"], [])
        return sum(pd.notna(row[a]) for a in axes), len(axes)
    ao = df.apply(applicable_observed, axis=1, result_type="expand")
    df["applicable_observed"] = ao[0]
    df["applicable_total"] = ao[1]

    # --- MCE ---
    df["mce_lower_bound"] = df["exposure_base"] * df["control_risk_observed"]
    df["mce_complete"] = df["exposure_base"] * df["control_risk_complete"]

    # save risk_metrics.parquet
    keep = [
        "proxy_address", "proxy_type", "controller_address", "controller_type",
        "act", "cci_a", "delay_hours", "glr", "pbs",
        "n_detectable_domains", "n_controlled_domains", "attribution_method",
        "upgrade_count", "upgrade_frequency_percentile",
        "interface_break", "unverified_new_impl",
        "mis_observed", "mis_complete", "exposure_base",
        "control_risk_observed", "control_risk_complete",
        "mce_lower_bound", "mce_complete",
        "risk_component_count", "risk_component_coverage",
        "applicable_observed", "applicable_total",
        "tx_count", "unique_callers", "safe_threshold", "safe_owner_count",
    ]
    rm = df[[c for c in keep if c in df.columns]].copy()
    rm.to_parquet(PROC / "risk_metrics.parquet", index=False)
    print(f"Wrote risk_metrics.parquet: {len(rm):,} rows")

    # ---------- Table C: activity by controller_type ----------
    def q(s, p):
        return s.quantile(p)
    g = df.groupby("controller_type")
    table_c = pd.DataFrame({
        "n_proxies": g.size(),
        "tx_count_median": g["tx_count"].median(),
        "tx_count_q1": g["tx_count"].quantile(0.25),
        "tx_count_q3": g["tx_count"].quantile(0.75),
        "unique_callers_median": g["unique_callers"].median(),
        "unique_callers_q1": g["unique_callers"].quantile(0.25),
        "unique_callers_q3": g["unique_callers"].quantile(0.75),
        "exposure_base_median": g["exposure_base"].median(),
        "cci_a_median": g["cci_a"].median(),
        "mce_complete_median": g["mce_complete"].median(),
        "mce_lower_bound_median": g["mce_lower_bound"].median(),
        "complete_case_n": g.apply(lambda x: x["mce_complete"].notna().sum(), include_groups=False),
    }).reset_index()
    table_c.to_csv(OUT_TABLES / "table_c_activity_by_controller_type.csv", index=False)
    print(f"Wrote Table C ({len(table_c)} controller types)")

    # ---------- Table E: concentration per controller_address ----------
    def concentration(mce_col: str, label: str):
        sub = df[df[mce_col].notna() & df["controller_address"].notna()]
        if sub.empty:
            print(f"  [{label}] no data")
            return None
        cm = sub.groupby("controller_address")[mce_col].sum().sort_values(ascending=False)
        share = cm / cm.sum()
        hhi = float((share ** 2).sum())
        # Gini
        x = np.sort(cm.values)
        n = len(x)
        gini = float((2 * np.sum((np.arange(1, n + 1)) * x) / (n * x.sum())) - (n + 1) / n) if x.sum() > 0 else np.nan
        cum = share.cumsum()
        nak33 = int((cum < 0.33).sum() + 1)
        nak50 = int((cum < 0.50).sum() + 1)
        topk = {f"top_{k}_share": float(share.iloc[:k].sum()) for k in (1, 5, 10, 20)}
        row = {"label": label, "n_controllers": len(cm), "HHI": hhi, "Gini": gini,
               "Nakamoto_33": nak33, "Nakamoto_50": nak50, **topk}
        return row

    rows = []
    r_lb = concentration("mce_lower_bound", "lower_bound")
    if r_lb:
        rows.append(r_lb)
        pd.DataFrame([r_lb]).to_csv(OUT_TABLES / "table_e_concentration_lower_bound.csv", index=False)
    r_cc = concentration("mce_complete", "complete")
    if r_cc:
        pd.DataFrame([r_cc]).to_csv(OUT_TABLES / "table_e_concentration_complete.csv", index=False)
    else:
        print("  Table E complete: no complete-case MCE (expected — GLR/PBS/MIS missing)")

    # ---------- coverage ----------
    total = len(df)
    cov = []
    for m in ["act", "cci_a", "glr", "pbs", "mis_observed", "exposure_base",
              "control_risk_complete", "mce_complete", "mce_lower_bound"]:
        obs = int(df[m].notna().sum())
        cov.append({"metric": m, "observed_n": obs, "total_n": total,
                    "coverage_rate": round(obs / total, 4)})
    pd.DataFrame(cov).to_csv(OUT_TABLES / "risk_metric_data_coverage.csv", index=False)
    print("Wrote coverage report")

    # ---------- console summary ----------
    print("\n=== coverage ===")
    print(pd.DataFrame(cov).to_string(index=False))
    print("\n=== Table C ===")
    print(table_c.to_string(index=False))
    if r_lb:
        print("\n=== Table E (lower_bound) ===")
        for k, v in r_lb.items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
