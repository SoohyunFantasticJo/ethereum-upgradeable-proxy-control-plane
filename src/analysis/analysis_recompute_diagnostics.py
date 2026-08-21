"""Recompute construct, governance, transition-missingness, and candidate-composite diagnostics from existing frozen outputs."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path("data/processed")
V2   = Path("outputs/experiments_v2")
V3   = Path("outputs/experiments_v3")
FIN  = Path("outputs/final")
OUT  = Path("outputs/cose")
OUT.mkdir(parents=True, exist_ok=True)

RNG = np.random.default_rng(42)


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def ci_str(k, n):
    lo, hi = wilson(k, n)
    return f"[{lo*100:.1f}–{hi*100:.1f}%]" if n else ""


def head(t):
    print("\n" + "=" * 70)
    print(t)
    print("=" * 70)


# ════════════════════════════════════════════════════════
# Processing step.
# ════════════════════════════════════════════════════════
head("A1 — PBS construct validity: function-domain gating distribution")

fn = pd.read_csv(V3 / "exp3v3_function_level.csv")
print(f"records {len(fn):,}    {fn['impl'].nunique()}  "
      f"proxy {fn['proxy_address'].nunique()}")

# Processing step.
LABEL = {
    "OWNER": "owner-gated",
    "ROLE": "role-gated",
    "MSGSENDER_CHECK": "direct msg.sender check",
    "PUBLIC_UNGATED": "public / ungated",
    "OTHER_MODIFIER": "other modifier",
    "EXCLUDED_STANDARD": "standard AccessControl (excluded)",
    "UNCLEAR": "unresolved",
}
dist = fn["gating_kind"].value_counts().rename_axis("gating_kind").reset_index(name="n")
dist["label"] = dist["gating_kind"].map(LABEL).fillna(dist["gating_kind"])
dist["pct_all"] = (dist["n"] / len(fn) * 100).round(1)
incl = fn[fn["gating_kind"] != "EXCLUDED_STANDARD"]
dist["pct_evaluated"] = dist.apply(
    lambda r: round(r["n"] / len(incl) * 100, 1)
    if r["gating_kind"] != "EXCLUDED_STANDARD" else None, axis=1)
dist = dist[["gating_kind", "label", "n", "pct_all", "pct_evaluated"]]
print("\n[A1-1] overall ")
print(dist.to_string(index=False))
dist.to_csv(OUT / "a1_gating_distribution_overall.csv", index=False)
print(f"\n   (  ): {len(incl):,}")

# Processing step.
ct = pd.crosstab(fn["domain"], fn["gating_kind"])
ct["total"] = ct.sum(axis=1)
ct = ct.sort_values("total", ascending=False)
print("\n[A1-2] domain by gating")
print(ct.to_string())
ct.to_csv(OUT / "a1_gating_by_domain.csv")

# Processing step.
rows = []
for dom, g in fn.groupby("domain"):
    g_ev = g[g["gating_kind"] != "EXCLUDED_STANDARD"]
    n_ev = len(g_ev)
    if n_ev == 0:
        continue
    n_own = int((g_ev["gating_kind"] == "OWNER").sum())
    n_role = int((g_ev["gating_kind"] == "ROLE").sum())
    n_priv = n_own + n_role + int((g_ev["gating_kind"] == "OTHER_MODIFIER").sum())
    n_msg = int((g_ev["gating_kind"] == "MSGSENDER_CHECK").sum())
    n_pub = int((g_ev["gating_kind"] == "PUBLIC_UNGATED").sum())
    rows.append({
        "domain": dom,
        "evaluated_functions": n_ev,
        "owner_gated": n_own,
        "role_gated": n_role,
        "other_modifier": int((g_ev["gating_kind"] == "OTHER_MODIFIER").sum()),
        "msgsender_check": n_msg,
        "public_ungated": n_pub,
        "owner_or_role_rate": round((n_own + n_role) / n_ev, 4),
        "owner_or_role_ci": ci_str(n_own + n_role, n_ev),
        "explicitly_gated_rate": round(n_priv / n_ev, 4),
        "public_ungated_rate": round(n_pub / n_ev, 4),
    })
a13 = pd.DataFrame(rows).sort_values("evaluated_functions", ascending=False)
print("\n[A1-3] gating rate by domain (   )")
print(a13[["domain", "evaluated_functions", "owner_gated", "role_gated",
           "msgsender_check", "public_ungated",
           "owner_or_role_rate", "public_ungated_rate"]].to_string(index=False))
a13.to_csv(OUT / "a1_domain_gating_rates.csv", index=False)

# A1-4. address-comparison coverage
cmp_ok = fn[fn["same_as_controller"].notna()]
print(f"\n[A1-4] address comparison available {len(cmp_ok)}/{len(fn)} "
      f"({len(cmp_ok)/len(fn)*100:.1f}%)")
print(cmp_ok["gating_kind"].value_counts().to_string())
pd.DataFrame([{
    "total_records": len(fn),
    "excluded_standard": int((fn["gating_kind"] == "EXCLUDED_STANDARD").sum()),
    "evaluated": len(incl),
    "address_comparable": len(cmp_ok),
    "address_comparable_rate_of_evaluated": round(len(cmp_ok)/len(incl), 4),
    "note": "positive-only:  owner  sampled FP rate ",
}]).to_csv(OUT / "a1_address_comparison_coverage.csv", index=False)

print("\n  ※  verification owner   ")
print("     false-positive rate(-owner owner )  .")
print("     A1   MSGSENDER_CHECK·PUBLIC_UNGATED   .")

# ════════════════════════════════════════════════════════
# Processing step.
# ════════════════════════════════════════════════════════
head("A2 — Safe / Timelock   ")

ctrl = pd.read_parquet(DATA / "controllers.parquet")
risk = pd.read_parquet(DATA / "risk_metrics.parquet")

# Processing step.
safe = ctrl[ctrl["controller_type"] == "Safe"].copy()
safe = safe.dropna(subset=["safe_threshold", "safe_owner_count"])
safe["threshold"] = safe["safe_threshold"].astype(int)
safe["owners"] = safe["safe_owner_count"].astype(int)
safe["ratio"] = safe["threshold"] / safe["owners"]

n_safe = len(safe)
n_1of = int((safe["threshold"] == 1).sum())
lo, hi = wilson(n_1of, n_safe)
print(f"Safe {n_safe:,}")
print(f"  1-of-n: {n_1of:,} ({n_1of/n_safe*100:.1f}%)  {ci_str(n_1of, n_safe)}")
print(f"  threshold >= 2: {n_safe-n_1of:,} ({(n_safe-n_1of)/n_safe*100:.1f}%)")

th = safe["threshold"].value_counts().sort_index().rename_axis("threshold").reset_index(name="n")
th["pct"] = (th["n"] / n_safe * 100).round(1)
print("\n[A2-1] threshold ")
print(th.to_string(index=False))
th.to_csv(OUT / "a2_safe_threshold_distribution.csv", index=False)

ow = safe["owners"].value_counts().sort_index().rename_axis("owner_count").reset_index(name="n")
ow["pct"] = (ow["n"] / n_safe * 100).round(1)
ow.to_csv(OUT / "a2_safe_owner_distribution.csv", index=False)

# Processing step.
bins = [0, 0.25, 0.34, 0.5, 0.67, 1.01]
labels = ["<25%", "25–33%", "34–50%", "51–66%", "67–100%"]
safe["ratio_band"] = pd.cut(safe["ratio"], bins=bins, labels=labels, right=False)
rb = safe["ratio_band"].value_counts().reindex(labels).rename_axis("threshold_owner_ratio").reset_index(name="n")
rb["pct"] = (rb["n"] / n_safe * 100).round(1)
print("\n[A2-2] threshold/owner  ")
print(rb.to_string(index=False))
rb.to_csv(OUT / "a2_safe_ratio_bands.csv", index=False)

# Processing step.
combo = (safe.groupby(["threshold", "owners"]).size()
         .reset_index(name="n").sort_values("n", ascending=False).head(12))
combo["pct"] = (combo["n"] / n_safe * 100).round(1)
combo["label"] = combo.apply(lambda r: f"{r['threshold']}-of-{r['owners']}", axis=1)
print("\n[A2-3]  ")
print(combo[["label", "n", "pct"]].to_string(index=False))
combo.to_csv(OUT / "a2_safe_threshold_owner_combos.csv", index=False)

# Processing step.
tl = ctrl[ctrl["controller_type"] == "Timelock"].copy()
tl = tl.dropna(subset=["timelock_delay_hours"])
n_tl = len(tl)
d = pd.to_numeric(tl["timelock_delay_hours"], errors="coerce")
zero = np.isclose(d, 0.0, atol=1e-12)
eq24 = np.isclose(d, 24.0, atol=1e-12)
eq72 = np.isclose(d, 72.0, atol=1e-12)
dlabels = ["d = 0", "0 < d < 24 h", "d = 24 h",
           "24 < d < 72 h", "d = 72 h", "72 < d < 168 h",
           "d >= 168 h"]
band = pd.Series(pd.NA, index=tl.index, dtype="object")
band.loc[zero] = dlabels[0]
band.loc[(d > 0) & (d < 24) & ~zero & ~eq24] = dlabels[1]
band.loc[eq24] = dlabels[2]
band.loc[(d > 24) & (d < 72) & ~eq24 & ~eq72] = dlabels[3]
band.loc[eq72] = dlabels[4]
band.loc[(d > 72) & (d < 168) & ~eq72] = dlabels[5]
band.loc[d >= 168] = dlabels[6]
db = band.value_counts().reindex(dlabels, fill_value=0).rename_axis("delay_band").reset_index(name="n")
db["pct"] = (db["n"] / n_tl * 100).round(1)
print(f"\n[A2-4] Timelock {n_tl:,} exact delay bands")
print(db.to_string(index=False))
db.to_csv(OUT / "a2_timelock_delay_bands.csv", index=False)

n_lt24 = int((d < 24).sum())
print(f"  d < 24 h: {n_lt24:,} ({n_lt24/n_tl*100:.1f}%)  {ci_str(n_lt24, n_tl)}")

# Processing step.
head("A2-5 — effective mitigation definition   ")

r = risk.copy()
r = r.merge(ctrl[["proxy_address", "safe_threshold", "safe_owner_count",
                  "timelock_delay_hours"]].drop_duplicates("proxy_address"),
            on="proxy_address", how="left", suffixes=("", "_c"))
for c in ["safe_threshold", "safe_owner_count", "timelock_delay_hours"]:
    if c + "_c" in r.columns:
        r[c] = r[c].fillna(r[c + "_c"])

ATTR = ["EOA", "Safe", "Timelock", "DAO/Governor", "Contract/Other"]
attr = r[r["controller_type"].isin(ATTR)].copy()
n_attr = len(attr)

def gov_nominal(row):
    return row["controller_type"] in ("Safe", "Timelock", "DAO/Governor")

def gov_effective(row):
    t = row["controller_type"]
    if t == "Safe":
        return pd.notna(row.get("safe_threshold")) and row["safe_threshold"] >= 2
    if t == "Timelock":
        return pd.notna(row.get("timelock_delay_hours")) and row["timelock_delay_hours"] >= 24
    if t == "DAO/Governor":
        return False   # verification 
    return False

attr["gov_nominal"] = attr.apply(gov_nominal, axis=1)
attr["gov_effective"] = attr.apply(gov_effective, axis=1)

n_nom = int(attr["gov_nominal"].sum())
n_eff = int(attr["gov_effective"].sum())
print(f"  {n_attr:,}")
print(f"   :   {n_nom:,} ({n_nom/n_attr*100:.1f}%)  {ci_str(n_nom, n_attr)}")
print(f"   :   {n_eff:,} ({n_eff/n_attr*100:.1f}%)  {ci_str(n_eff, n_attr)}")
print(f"  :            {n_nom-n_eff:,} ({(n_nom-n_eff)/n_attr*100:.1f}%p)")

detail = []
for t in ["Safe", "Timelock", "DAO/Governor"]:
    sub = attr[attr["controller_type"] == t]
    n = len(sub)
    e = int(sub["gov_effective"].sum())
    detail.append({
        "controller_type": t, "n": n, "effective": e,
        "not_effective": n - e,
        "effective_rate": round(e / n, 4) if n else None,
        "criterion": {"Safe": "threshold >= 2",
                      "Timelock": "delay >= 24h",
                      "DAO/Governor": "  verification → "}[t],
    })
detail.append({
    "controller_type": "TOTAL (governance)",
    "n": n_nom, "effective": n_eff, "not_effective": n_nom - n_eff,
    "effective_rate": round(n_eff / n_nom, 4) if n_nom else None,
    "criterion": "",
})
dd = pd.DataFrame(detail)
print("\n")
print(dd.to_string(index=False))
dd.to_csv(OUT / "a2_effective_mitigation.csv", index=False)

pd.DataFrame([{
    "denominator": "attributed controllers",
    "n": n_attr,
    "nominal_governance": n_nom,
    "nominal_rate": round(n_nom / n_attr, 4),
    "nominal_ci": ci_str(n_nom, n_attr),
    "effective_governance": n_eff,
    "effective_rate": round(n_eff / n_attr, 4),
    "effective_ci": ci_str(n_eff, n_attr),
    "gap_pp": round((n_nom - n_eff) / n_attr * 100, 1),
}]).to_csv(OUT / "a2_governance_nominal_vs_effective.csv", index=False)

# ════════════════════════════════════════════════════════
# Processing step.
# ════════════════════════════════════════════════════════
head("A5 — Transition   / ABI  ")

tr = pd.read_csv(FIN / "exp2_revised_transition_results.csv")
ASSESS = ["NO_CHANGE", "ADDITION_ONLY", "FUNCTION_REMOVED", "SIGNATURE_CHANGED"]
tr["assessable"] = tr["change_type_fixed"].isin(ASSESS)

print(f"overall transition {len(tr):,}   lineage {tr['proxy_address'].nunique()}")
print(f"  decidable {int(tr['assessable'].sum())} /  {int((~tr['assessable']).sum())}")

# Processing step.
excl = tr[~tr["assessable"]]["change_type_fixed"].value_counts().rename_axis("reason").reset_index(name="n")
excl["pct_of_all"] = (excl["n"] / len(tr) * 100).round(1)
print("\n[A5-1]  ")
print(excl.to_string(index=False))
excl.to_csv(OUT / "a5_exclusion_reasons.csv", index=False)

# Processing step.
ct2 = pd.crosstab(tr["proxy_type"], tr["assessable"])
ct2.columns = ["excluded", "assessable"]
ct2["total"] = ct2.sum(axis=1)
ct2["assessable_rate"] = (ct2["assessable"] / ct2["total"]).round(4)
print("\n[A5-2] proxy type")
print(ct2.to_string())
ct2.to_csv(OUT / "a5_assessable_by_proxy_type.csv")

# Processing step.
upg = pd.read_parquet(DATA / "upgrades.parquet")
cb_p = DATA / "creation_blocks.parquet"
cbdf = pd.read_parquet(cb_p) if cb_p.exists() else None
act = pd.read_parquet(DATA / "activity.parquet")

t2 = tr.merge(upg[["proxy_address", "upgrade_count"]].drop_duplicates("proxy_address"),
              on="proxy_address", how="left")
t2 = t2.merge(act[["contract_address", "tx_count", "unique_callers"]]
                .rename(columns={"contract_address": "proxy_address"})
                .drop_duplicates("proxy_address"),
              on="proxy_address", how="left")
if cbdf is not None:
    cbdf2 = cbdf.copy()
    cbdf2["proxy_address"] = cbdf2["address"]
    cbdf2["creation_year"] = pd.to_datetime(cbdf2["creation_ts"]).dt.year
    t2 = t2.merge(cbdf2[["proxy_address", "creation_year"]].drop_duplicates("proxy_address"),
                  on="proxy_address", how="left")

cmp_rows = []
for var in ["upgrade_count", "tx_count", "unique_callers"]:
    if var not in t2.columns:
        continue
    a = t2[t2["assessable"]][var].dropna()
    b = t2[~t2["assessable"]][var].dropna()
    cmp_rows.append({
        "variable": var,
        "assessable_n": len(a), "assessable_median": round(float(a.median()), 2),
        "assessable_mean": round(float(a.mean()), 2),
        "excluded_n": len(b), "excluded_median": round(float(b.median()), 2),
        "excluded_mean": round(float(b.mean()), 2),
    })
cmpdf = pd.DataFrame(cmp_rows)
print("\n[A5-3] decidable vs   comparison")
print(cmpdf.to_string(index=False))
cmpdf.to_csv(OUT / "a5_assessable_vs_excluded.csv", index=False)

if "creation_year" in t2.columns:
    cy = pd.crosstab(t2["creation_year"], t2["assessable"])
    cy.columns = ["excluded", "assessable"]
    cy["total"] = cy.sum(axis=1)
    cy["assessable_rate"] = (cy["assessable"] / cy["total"]).round(4)
    print("\n[A5-4]   decidable")
    print(cy.to_string())
    cy.to_csv(OUT / "a5_assessable_by_creation_year.csv")

# Processing step.
pd.DataFrame([{
    "estimand": "state-changing interface-break rate",
    "population": "observed Upgraded events representing consecutive implementation pairs",
    "sampling_unit": "unique lineage (direct proxy + unique beacon)",
    "sample_size_lineages": 200,
    "random_seed": 42,
    "total_transitions_in_sample": len(tr),
    "assessable_transitions": int(tr["assessable"].sum()),
    "excluded_transitions": int((~tr["assessable"]).sum()),
    "denominator_for_reported_rate": int(tr["assessable"].sum()),
    "duplicate_removal": "same (impl_old, impl_new) pair deduplicated; max 2 per lineage",
    "note": "34.6% is conditional on ABI availability, not a population-wide rate",
}]).to_csv(OUT / "a5_estimand_definition.csv", index=False)

# ════════════════════════════════════════════════════════
# Processing step.
# ════════════════════════════════════════════════════════
head("A6 — CSW/MCE  definition  ")

m1 = pd.read_csv(V2 / "exp5v2_table_m1_rank_similarity.csv")
print(m1.to_string(index=False))
m1.to_csv(OUT / "a6_rank_similarity.csv", index=False)

# Processing step.
cr = risk["control_risk_observed"].dropna()
n_sat = int((cr >= 0.999).sum())
print(f"\n[A6-1] CSW ")
print(f"  CSW = 1.0: {n_sat:,}/{len(cr):,} ({n_sat/len(cr)*100:.1f}%)")
axes = {"cci_a": "CCI-A", "glr": "GLR", "pbs": "PBS", "mis_observed": "MIS"}
sat_rows = []
for c, lab in axes.items():
    s = risk[c].dropna()
    n1 = int((s >= 0.999).sum())
    sat_rows.append({"axis": lab, "n_nonnull": len(s), "n_at_max": n1,
                     "rate_at_max": round(n1/len(s), 4) if len(s) else None})
sat = pd.DataFrame(sat_rows)
print(sat.to_string(index=False))
sat.to_csv(OUT / "a6_csw_saturation_by_axis.csv", index=False)

# Processing step.
exp_grp = (risk.dropna(subset=["exposure_base", "controller_address"])
           .groupby("controller_address")["exposure_base"].sum())
mce_grp = (risk.dropna(subset=["mce_lower_bound", "controller_address"])
           .groupby("controller_address")["mce_lower_bound"].sum())
common = exp_grp.index.intersection(mce_grp.index)
er = exp_grp[common].rank(ascending=False)
mr = mce_grp[common].rank(ascending=False)
shift = (er - mr)

big_up = shift[shift >= 100].index      # MCE  
big_dn = shift[shift <= -100].index     # 
print(f"\n[A6-2] 100  :  {len(big_up):,}   {len(big_dn):,}")

def profile(addrs, label):
    sub = risk[risk["controller_address"].isin(addrs)]
    if not len(sub):
        return None
    return {
        "group": label, "n_controllers": len(addrs), "n_proxies": len(sub),
        "pct_eoa": round((sub["controller_type"] == "EOA").mean() * 100, 1),
        "pct_safe": round((sub["controller_type"] == "Safe").mean() * 100, 1),
        "mean_pbs": round(float(sub["pbs"].mean()), 4),
        "pct_pbs_1": round(float((sub["pbs"] >= 0.999).mean() * 100), 1),
        "mean_mis": round(float(sub["mis_observed"].dropna().mean()), 4)
        if sub["mis_observed"].notna().any() else None,
        "pct_break": round(float((sub["interface_break"] == 1).mean() * 100), 1)
        if "interface_break" in sub.columns else None,
        "median_tx": round(float(sub["tx_count"].median()), 1),
    }

prof = [p for p in [profile(big_up, "rank_up_100+"),
                    profile(big_dn, "rank_down_100+"),
                    profile(common, "all")] if p]
pdf = pd.DataFrame(prof)
print(pdf.to_string(index=False))
pdf.to_csv(OUT / "a6_rank_shift_profile.csv", index=False)

# Processing step.
head("A6-3 — controller-unresolved UUPS  ")

def gini(x):
    x = np.sort(np.asarray(x, float))
    x = x[x > 0]
    n = len(x)
    if n == 0:
        return np.nan
    return float((2 * np.arange(1, n + 1) - n - 1) @ x / (n * x.sum()))

unres = risk[risk["controller_type"] == "UUPS-Opaque"]
n_unres = len(unres)
exp_unres = unres["exposure_base"].fillna(0).sum()
base = mce_grp.values

scen = []
scen.append({"scenario": "exclude unresolved (reported)",
             "n_controllers": len(base), "gini": round(gini(base), 4),
             "note": " "})

# Processing step.
lower = np.concatenate([base, unres["exposure_base"].fillna(0).values])
scen.append({"scenario": "lower bound: each unresolved is a distinct controller",
             "n_controllers": len(lower), "gini": round(gini(lower), 4),
             "note": "  "})

# Processing step.
upper = np.concatenate([base, [exp_unres]])
scen.append({"scenario": "upper bound: all unresolved share one controller",
             "n_controllers": len(upper), "gini": round(gini(upper), 4),
             "note": "  "})

sdf = pd.DataFrame(scen)
print(f"controller-unresolved UUPS {n_unres:,}   exposure {exp_unres:,.1f}")
print(sdf.to_string(index=False))
sdf.to_csv(OUT / "a6_unresolved_concentration_scenarios.csv", index=False)

# Processing step.
head(" ")
for f in sorted(OUT.glob("*.csv")):
    print(f"  {f.name}")
