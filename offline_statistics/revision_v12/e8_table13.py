"""
Revision v12 — E8: Table 13 exclusion indicators (Reviewer 2, comment 2)

Problem in v11
  The manuscript says repeated (impl_old, impl_new) pairs were capped at two
  occurrences per lineage, and that this removed 39 of 690 transitions.
  In code (exp2_v2_transition.py) the 39 records come from `old == new`
  -> DUPLICATE_IMPL. No repeated-pair cap was ever applied.

What this script does
  1. Gives every sampled transition separate indicators:
       missing_endpoint, same_impl, repeated_pair (3rd+ occurrence of an ordered
       pair inside one lineage), abi_unavailable, assessable, breaking
  2. Reproduces the v11 numbers (690 / 39 / 344 / 119 / 16.21) as a check
  3. Regenerates Table 13 under two explicit eligibility designs
       A (primary): exclude missing_endpoint + same_impl; keep repeated pairs
       B (sensitivity): A + exclude repeated_pair (the rule the v11 text states)
     rate, lineage-cluster bootstrap CI, lineage-level Wilson CI, and
     missing-ABI bounds  k/eligible ... (k+unassessable)/eligible
  4. Missing-data comparison with three separate groups
       assessable / eligible-but-unassessable / excluded-by-design

Input  (read-only)
  outputs/final/exp2_revised_transition_results.csv
  data/processed/upgrades.parquet      (upgrade_count)
  data/processed/activity.parquet      (tx_count, unique_callers)
Output
  outputs/revision_v12/e8/*.csv, e8_summary.json

Run from project root:
  python revision_v12/e8_table13.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

TR_CSV = Path("outputs/final/exp2_revised_transition_results.csv")
DATA = Path("data/processed")
OUT = Path("outputs/revision_v12/e8")
OUT.mkdir(parents=True, exist_ok=True)

SEED = 42
N_BOOT = 5000
ASSESS = ["NO_CHANGE", "ADDITION_ONLY", "FUNCTION_REMOVED", "SIGNATURE_CHANGED"]
BRK = ["FUNCTION_REMOVED", "SIGNATURE_CHANGED"]
PAIR_CAP = 2

# v11 reported values (checkpoint)
V11 = {"total": 690, "duplicate_label": 39, "assessable": 344, "breaking": 119,
       "excluded_mean_upgrade_count": 16.21}


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def cluster_boot(df, ind, cluster="proxy_address", n_boot=N_BOOT, seed=SEED):
    """Ratio estimator, resampling lineages (clusters) with replacement."""
    g = df.groupby(cluster)[ind].agg(["sum", "count"])
    num = g["sum"].to_numpy(float)
    den = g["count"].to_numpy(float)
    nc = len(num)
    if nc == 0:
        return (np.nan, np.nan, np.nan)
    rng = np.random.default_rng(seed)
    st = np.empty(n_boot)
    for b in range(n_boot):
        i = rng.integers(0, nc, nc)
        sd = den[i].sum()
        st[b] = num[i].sum() / sd if sd > 0 else np.nan
    st = st[~np.isnan(st)]
    return (num.sum() / den.sum(), *np.percentile(st, [2.5, 97.5]))


def is_addr(x) -> bool:
    return isinstance(x, str) and x.startswith("0x") and len(x) == 42


def pct(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(100 * x, 1)


# ─────────────────────────────────────────────────────────────
# 1. indicators
# ─────────────────────────────────────────────────────────────
tr = pd.read_csv(TR_CSV)
tr["proxy_address"] = tr["proxy_address"].str.lower()
tr = tr.sort_values(["proxy_address", "transition_idx"]).reset_index(drop=True)
old = tr["impl_old"].where(tr["impl_old"].map(is_addr)).str.lower()
new = tr["impl_new"].where(tr["impl_new"].map(is_addr)).str.lower()

tr["missing_endpoint"] = old.isna() | new.isna()
tr["same_impl"] = ~tr["missing_endpoint"] & (old == new)
real = ~tr["missing_endpoint"] & ~tr["same_impl"]

tr["_pair"] = old + "->" + new
tr["pair_occurrence"] = np.nan
tr.loc[real, "pair_occurrence"] = (
    tr[real].groupby(["proxy_address", "_pair"]).cumcount() + 1)
tr["repeated_pair"] = real & (tr["pair_occurrence"] > PAIR_CAP)
tr["repeated_pair_any"] = real & (tr["pair_occurrence"] > 1)

ct = tr["change_type_fixed"].astype(str)
tr["abi_unavailable"] = ct.str.startswith("ABI_UNAVAILABLE") | (ct == "ABI_UNPARSEABLE")
tr["assessable"] = ct.isin(ASSESS)
tr["breaking"] = ct.isin(BRK)

# sanity: assessable / abi_unavailable must never overlap the design exclusions
bad = tr[(tr["same_impl"] | tr["missing_endpoint"]) & (tr["assessable"] | tr["abi_unavailable"])]
leftover = tr[real & ~tr["assessable"] & ~tr["abi_unavailable"]]

ind_cols = ["proxy_address", "proxy_type", "via_beacon", "transition_idx", "block",
            "impl_old", "impl_new", "change_type_fixed", "missing_endpoint",
            "same_impl", "pair_occurrence", "repeated_pair", "repeated_pair_any",
            "abi_unavailable", "assessable", "breaking"]
tr[ind_cols].to_csv(OUT / "e8_transition_indicators.csv", index=False)

xt = pd.crosstab(tr["change_type_fixed"],
                 [tr["missing_endpoint"].map({True: "missing", False: "-"}),
                  tr["same_impl"].map({True: "same", False: "-"})])
xt.to_csv(OUT / "e8_label_vs_indicator_crosstab.csv")

# ─────────────────────────────────────────────────────────────
# 2. v11 reproduction
# ─────────────────────────────────────────────────────────────
upg = (pd.read_parquet(DATA / "upgrades.parquet", columns=["proxy_address", "upgrade_count"])
       .assign(proxy_address=lambda d: d["proxy_address"].str.lower())
       .drop_duplicates("proxy_address"))
act = (pd.read_parquet(DATA / "activity.parquet",
                       columns=["contract_address", "tx_count", "unique_callers"])
       .rename(columns={"contract_address": "proxy_address"})
       .assign(proxy_address=lambda d: d["proxy_address"].str.lower())
       .drop_duplicates("proxy_address"))
t2 = tr.merge(upg, on="proxy_address", how="left").merge(act, on="proxy_address", how="left")

repro = {
    "total": len(tr),
    "duplicate_label": int((ct == "DUPLICATE_IMPL").sum()),
    "assessable": int(tr["assessable"].sum()),
    "breaking": int(tr["breaking"].sum()),
    "excluded_mean_upgrade_count": round(float(t2.loc[~t2["assessable"], "upgrade_count"].mean()), 2),
}
repro_rows = [{"item": k, "v11_reported": V11[k], "recomputed": v,
               "match": (abs(v - V11[k]) < 0.005)} for k, v in repro.items()]

# ─────────────────────────────────────────────────────────────
# 3. Table 13 under explicit designs
# ─────────────────────────────────────────────────────────────
designs = {
    "A_primary_exclude_same_and_missing": real,
    "B_sensitivity_also_cap_repeated_pairs": real & ~tr["repeated_pair"],
}
t13 = []
for name, elig in designs.items():
    e = tr[elig]
    a = e[e["assessable"]].copy()
    a["_brk"] = a["breaking"].astype(int)
    a["_rem"] = (a["change_type_fixed"] == "FUNCTION_REMOVED").astype(int)
    n_e, n_a = len(e), len(a)
    n_u = int((e["abi_unavailable"]).sum())
    k = int(a["_brk"].sum())
    p, lo, hi = cluster_boot(a, "_brk")
    pr, lor, hir = cluster_boot(a, "_rem")
    lg = a.groupby("proxy_address")["_brk"].max()
    kl, nl = int(lg.sum()), len(lg)
    wl = wilson(kl, nl)
    t13.append({
        "design": name,
        "transitions_total": len(tr),
        "excluded_missing_endpoint": int(tr["missing_endpoint"].sum()),
        "excluded_same_impl": int(tr["same_impl"].sum()),
        "excluded_repeated_pair": int((real & ~elig).sum()),
        "eligible": n_e,
        "eligible_abi_unavailable": n_u,
        "eligible_other_unassessable": n_e - n_a - n_u,
        "assessable": n_a,
        "assessable_lineages": a["proxy_address"].nunique(),
        "breaking": k,
        "breaking_rate_pct": pct(p),
        "breaking_cluster_boot_ci": f"[{pct(lo)}–{pct(hi)}%]",
        "removal_only": int(a["_rem"].sum()),
        "removal_rate_pct": pct(pr),
        "removal_cluster_boot_ci": f"[{pct(lor)}–{pct(hir)}%]",
        "lineage_any_breaking": f"{kl}/{nl}",
        "lineage_rate_pct": pct(kl / nl if nl else np.nan),
        "lineage_wilson_ci": f"[{pct(wl[0])}–{pct(wl[1])}%]",
        "missing_abi_bound_lower_pct": pct(k / n_e if n_e else np.nan),
        "missing_abi_bound_upper_pct": pct((k + (n_e - n_a)) / n_e if n_e else np.nan),
    })
t13df = pd.DataFrame(t13)
t13df.T.to_csv(OUT / "e8_table13_v12.csv", header=False)

# ─────────────────────────────────────────────────────────────
# 4. missing-data comparison (three separate groups)
# ─────────────────────────────────────────────────────────────
grp = np.select(
    [tr["missing_endpoint"], tr["same_impl"], tr["assessable"], real],
    ["excluded_missing_endpoint", "excluded_same_impl",
     "assessable", "eligible_unassessable"], default="other")   # design A groups
t2["group"] = grp
comp = []
for var in ["upgrade_count", "tx_count", "unique_callers"]:
    for gname in ["assessable", "eligible_unassessable", "excluded_same_impl",
                  "excluded_missing_endpoint", "repeated_pair_(B only)",
                  "v11_pooled_non_assessable"]:
        if gname == "v11_pooled_non_assessable":
            s = t2.loc[~t2["assessable"], var]
        elif gname == "repeated_pair_(B only)":
            s = t2.loc[t2["repeated_pair"], var]
        else:
            s = t2.loc[t2["group"] == gname, var]
        s = s.dropna()
        comp.append({"variable": var, "group": gname, "n": len(s),
                     "median": round(float(s.median()), 2) if len(s) else None,
                     "mean": round(float(s.mean()), 2) if len(s) else None})
    a_ = t2.loc[t2["group"] == "assessable", var].dropna()
    u_ = t2.loc[t2["group"] == "eligible_unassessable", var].dropna()
    if len(a_) and len(u_):
        st = mannwhitneyu(a_, u_, alternative="two-sided")
        comp.append({"variable": var, "group": "MWU assessable vs eligible_unassessable",
                     "n": len(a_) + len(u_), "median": None,
                     "mean": None, "p_value": float(st.pvalue)})
compdf = pd.DataFrame(comp)
compdf.to_csv(OUT / "e8_missing_data_comparison.csv", index=False)

# ─────────────────────────────────────────────────────────────
# print + summary
# ─────────────────────────────────────────────────────────────
pd.set_option("display.width", 200)
print("=" * 70)
print("E8 — Table 13 exclusion indicators")
print("=" * 70)
print(f"\n[indicator counts]  total {len(tr)}  lineages {tr['proxy_address'].nunique()}")
for c in ["missing_endpoint", "same_impl", "repeated_pair_any", "repeated_pair",
          "abi_unavailable", "assessable", "breaking"]:
    print(f"  {c:20s} {int(tr[c].sum())}")
print(f"\n  overlap design-excluded & assessable/abi: {len(bad)}  (must be 0)")
print(f"  eligible but neither assessable nor abi_unavailable: {len(leftover)}")
if len(leftover):
    print(leftover["change_type_fixed"].value_counts().to_string())
print("\n[label vs indicator]")
print(xt.to_string())
print("\n[v11 reproduction]")
print(pd.DataFrame(repro_rows).to_string(index=False))
print("\n[Table 13 v12]")
print(t13df.T.to_string(header=False))
print("\n[missing-data comparison]")
print(compdf.to_string(index=False))

json.dump({"seed": SEED, "n_boot": N_BOOT, "pair_cap": PAIR_CAP,
           "v11_reproduction": repro_rows, "table13": t13,
           "n_overlap_bad": len(bad), "n_leftover": len(leftover)},
          open(OUT / "e8_summary.json", "w"), indent=2, default=str)
print(f"\n-> {OUT}/")
