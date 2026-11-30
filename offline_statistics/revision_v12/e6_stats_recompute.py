"""
Revision v12 — E6: executable recomputation of inferential statistics (R1-2, R1-3)

Every number here is recomputed from processed records (data/processed/*.parquet).
Stored v11 tables are read ONLY in the separate "consistency check" step.

  A. Logistic regressions (controller_regression.py, verbatim spec)
       Model A governance / Model B EOA control; Spec1 (age), Spec2 (cohort, ref=2023)
       cluster-robust SE by controller_address; standard SE shown side by side
  B. Activity by controller type (mc_analysis.py MC6)
       B1 proxy-level Kruskal-Wallis, eta^2, pairwise MWU + Bonferroni(x10), rank-biserial
       B2 controller-cluster permutation tests (labels permuted across controllers,
          proxies of one controller move together; ranks fixed -> exact same H statistic)
       B3 controller-level KW (one observation per controller = median tx)
       B4 median 95% CI: proxy-resampling bootstrap (v11 unit, now seeded) and
          controller-cluster bootstrap
  C. Consistency check vs stored v11 tables (if present)

Seeds: 42 everywhere. B_PERM = 2000, B_BOOT = 2000.
Run  : python revision_v12/e6_stats_recompute.py
Out  : outputs/revision_v12/e6/
"""
from __future__ import annotations

import json
import warnings
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from scipy.stats import rankdata

warnings.filterwarnings("ignore")
DATA = Path("data/processed")
OUT = Path("outputs/revision_v12/e6")
OUT.mkdir(parents=True, exist_ok=True)
OBS_END = pd.Timestamp("2026-06-11", tz="UTC")
SEED, B_PERM, B_BOOT = 42, 2000, 2000
CT_ORDER = ["EOA", "Safe", "Timelock", "DAO/Governor", "Contract/Other"]


def head(t):
    print("\n" + "=" * 72); print(t); print("=" * 72)


# ─────────────────────────────────────────────────────────────
# data (controller_regression.py construction)
# ─────────────────────────────────────────────────────────────
risk = pd.read_parquet(DATA / "risk_metrics.parquet")
cb = pd.read_parquet(DATA / "creation_blocks.parquet")
c = cb.copy()
c["creation_ts"] = pd.to_datetime(c["creation_ts"], utc=True)
c["deployment_year"] = c["creation_ts"].dt.year
c["contract_age_mo"] = (OBS_END - c["creation_ts"]).dt.days / 30.44
c["addr_l"] = c["address"].str.lower()
r = risk.copy()
r["addr_l"] = r["proxy_address"].str.lower()
r = r.merge(c[["addr_l", "deployment_year", "contract_age_mo"]].drop_duplicates("addr_l"),
            on="addr_l", how="left")

main = r[r["controller_type"].notna() & (r["controller_type"] != "UUPS-Opaque")].copy()
main["governance"] = main["controller_type"].isin(["Safe", "Timelock", "DAO/Governor"]).astype(int)
main["eoa_control"] = (main["controller_type"] == "EOA").astype(int)
main["log_tx"] = np.log1p(main["tx_count"].fillna(0))
main["is_uups"] = (main["proxy_type"] == "UUPS").astype(float)
main["is_beacon"] = (main["proxy_type"] == "Beacon").astype(float)
main["cohort"] = main["deployment_year"]
main.loc[main["cohort"] < 2020, "cohort"] = 2020
YRS = [2020, 2021, 2022, 2024, 2025, 2026]
for y in YRS:
    main[f"yr_{y}"] = np.where(main["cohort"].isna(), np.nan, (main["cohort"] == y).astype(float))
BASE = ["log_tx", "is_uups", "is_beacon"]
SPECS = {"spec1_age": BASE + ["contract_age_mo"],
         "spec2_cohort": BASE + [f"yr_{y}" for y in YRS]}
print(f"main population {len(main):,}  creation available {main['contract_age_mo'].notna().sum():,}")

# ─────────────────────────────────────────────────────────────
# A. regressions
# ─────────────────────────────────────────────────────────────
head("A. logistic regressions (cluster = controller_address)")
reg_rows = []
for y_col, mname in [("governance", "A_governance"), ("eoa_control", "B_eoa")]:
    for sname, feats in SPECS.items():
        d = main.dropna(subset=feats + [y_col])
        X = sm.add_constant(d[feats].astype(float), has_constant="add")
        y = d[y_col].astype(int).values
        g = d["controller_address"].fillna("__na__").astype(str).values
        rc = sm.Logit(y, X).fit(disp=0, maxiter=800, cov_type="cluster", cov_kwds={"groups": g})
        rs = sm.Logit(y, X).fit(disp=0, maxiter=800)
        ci = np.asarray(rc.conf_int())
        for i, f in enumerate(["const"] + feats):
            if f == "const":
                continue
            reg_rows.append({"model": mname, "spec": sname, "n": len(y),
                             "clusters": len(set(g)), "variable": f,
                             "odds_ratio": round(float(np.exp(rc.params.iloc[i])), 4),
                             "ci_lower": round(float(np.exp(ci[i, 0])), 4),
                             "ci_upper": round(float(np.exp(ci[i, 1])), 4),
                             "p_cluster": round(float(rc.pvalues.iloc[i]), 4),
                             "p_standard": round(float(rs.pvalues.iloc[i]), 4)})
reg = pd.DataFrame(reg_rows)
reg.to_csv(OUT / "e6_A_regressions.csv", index=False)
print(reg.to_string(index=False))

# ─────────────────────────────────────────────────────────────
# B. activity by controller type
# ─────────────────────────────────────────────────────────────
head("B. activity (tx_count) by controller type")
kw = r[r["controller_type"].isin(CT_ORDER)].dropna(subset=["tx_count"]).copy()
kw["ctrl"] = kw["controller_address"].fillna("__na__").str.lower()
mixed = kw.groupby("ctrl")["controller_type"].nunique()
print(f"proxies {len(kw):,}  controllers {kw['ctrl'].nunique():,}  "
      f"controllers with >1 type: {(mixed > 1).sum()}")
# one type per controller (modal) for cluster permutation
ctype_of = kw.groupby("ctrl")["controller_type"].agg(lambda s: s.mode().iloc[0])
kw["ctype_c"] = kw["ctrl"].map(ctype_of)

# B1 proxy-level (v11)
groups = {ct: kw.loc[kw["controller_type"] == ct, "tx_count"].values for ct in CT_ORDER}
H, p_kw = stats.kruskal(*groups.values())
N = sum(len(v) for v in groups.values()); k = len(CT_ORDER)
eta2 = (H - k + 1) / (N - k)
pairs = []
for a, b in combinations(CT_ORDER, 2):
    u, p = stats.mannwhitneyu(groups[a], groups[b], alternative="two-sided")
    pairs.append({"group_a": a, "group_b": b, "U": float(u), "p_raw": p,
                  "p_bonferroni": min(p * 10, 1.0),
                  "rank_biserial_r": round(1 - 2 * u / (len(groups[a]) * len(groups[b])), 4)})

# B2 cluster permutation (ranks fixed; permute controller labels).
#    Tie correction is a constant under permutation, so the uncorrected H gives the same p.
rng = np.random.default_rng(SEED)
ranks = rankdata(kw["tx_count"].values)
ctrl_codes, ctrl_idx = np.unique(kw["ctrl"].values, return_inverse=True)
ctrl_type = ctype_of.reindex(ctrl_codes).values


def H_from(lbl_proxy, rk, cats):
    n = len(rk); s = 0.0
    for ct in cats:
        m = lbl_proxy == ct
        if m.sum():
            s += rk[m].sum() ** 2 / m.sum()
    return 12 / (n * (n + 1)) * s - 3 * (n + 1)


lbl = ctrl_type[ctrl_idx]
H_obs = H_from(lbl, ranks, CT_ORDER)
Hp = np.array([H_from(rng.permutation(ctrl_type)[ctrl_idx], ranks, CT_ORDER) for _ in range(B_PERM)])
p_kw_cluster = (1 + (Hp >= H_obs).sum()) / (B_PERM + 1)

for prow in pairs:
    a, b = prow["group_a"], prow["group_b"]
    m = np.isin(lbl, [a, b])
    rk = rankdata(kw["tx_count"].values[m]); ci_ = ctrl_idx[m]
    sub_codes, sub_inv = np.unique(ci_, return_inverse=True)
    t_sub = ctrl_type[sub_codes]
    obs = rk[t_sub[sub_inv] == a].mean() - rk[t_sub[sub_inv] == b].mean()
    perm = np.empty(B_PERM)
    for i in range(B_PERM):
        tp = rng.permutation(t_sub)[sub_inv]
        perm[i] = rk[tp == a].mean() - rk[tp == b].mean()
    pc = (1 + (np.abs(perm) >= abs(obs)).sum()) / (B_PERM + 1)
    prow.update({"n_ctrl_a": int((t_sub == a).sum()), "n_ctrl_b": int((t_sub == b).sum()),
                 "p_cluster_perm": pc, "p_cluster_perm_bonf": min(pc * 10, 1.0)})

# B3 controller-level KW
cl = kw.groupby("ctrl").agg(tx_med=("tx_count", "median")).join(ctype_of.rename("ct"))
Hc, pc_kw = stats.kruskal(*[cl.loc[cl["ct"] == ct, "tx_med"].values for ct in CT_ORDER])
eta2_c = (Hc - k + 1) / (len(cl) - k)

kw_tab = pd.DataFrame([
    {"test": "KW proxy-level (v11 unit)", "n": N, "H": H, "p": p_kw, "eta_squared": eta2},
    {"test": f"KW proxy-level, controller-cluster permutation (B={B_PERM})", "n": N,
     "H": H, "p": p_kw_cluster, "eta_squared": eta2},
    {"test": "KW controller-level (median tx per controller)", "n": len(cl), "H": Hc,
     "p": pc_kw, "eta_squared": eta2_c}])
post = pd.DataFrame(pairs)
kw_tab.to_csv(OUT / "e6_B_kruskal.csv", index=False)
post.to_csv(OUT / "e6_B_posthoc.csv", index=False)
print(kw_tab.to_string(index=False))
print(post.to_string(index=False))

# B4 median CIs
desc = []
rng_b = np.random.default_rng(SEED)
for ct in CT_ORDER:
    sub = kw[kw["controller_type"] == ct]
    v = sub["tx_count"].values
    bp = [np.median(rng_b.choice(v, len(v), replace=True)) for _ in range(B_BOOT)]
    by_c = [g["tx_count"].values for _, g in sub.groupby("ctrl")]
    nc = len(by_c)
    bc = [np.median(np.concatenate([by_c[j] for j in rng_b.integers(0, nc, nc)])) for _ in range(B_BOOT)]
    desc.append({"controller_type": ct, "n_proxies": len(v), "n_controllers": nc,
                 "median_tx": float(np.median(v)),
                 "q25": float(np.percentile(v, 25)), "q75": float(np.percentile(v, 75)),
                 "ci_proxy_boot": f"[{np.percentile(bp, 2.5):.1f}, {np.percentile(bp, 97.5):.1f}]",
                 "ci_controller_cluster_boot": f"[{np.percentile(bc, 2.5):.1f}, {np.percentile(bc, 97.5):.1f}]"})
desc = pd.DataFrame(desc)
desc.to_csv(OUT / "e6_B_median_ci.csv", index=False)
print(desc.to_string(index=False))

# ─────────────────────────────────────────────────────────────
# C. consistency check vs stored v11 tables
# ─────────────────────────────────────────────────────────────
head("C. consistency check vs stored v11 tables")
checks = []
stored_reg = {("A_governance", "spec1_age"): "exp6v3_A_spec1_age.csv",
              ("A_governance", "spec2_cohort"): "exp6v3_A_spec2_cohort.csv",
              ("B_eoa", "spec1_age"): "exp6v3_B_spec1_age.csv",
              ("B_eoa", "spec2_cohort"): "exp6v3_B_spec2_cohort.csv"}
for (m, s), fn in stored_reg.items():
    hits = sorted(Path(".").glob(f"outputs/**/{fn}")) + sorted(Path(".").glob(f"data/**/{fn}"))
    if not hits:
        checks.append({"item": fn, "status": "stored table not found"}); continue
    st = pd.read_csv(hits[0])
    mine = reg[(reg["model"] == m) & (reg["spec"] == s)].set_index("variable")
    mx = max(abs(float(row.odds_ratio) - float(mine.loc[row.variable, "odds_ratio"]))
             for row in st.itertuples() if row.variable in mine.index)
    checks.append({"item": fn, "path": str(hits[0]), "max_abs_diff_OR": round(mx, 6)})
for fn, key in [("mc6_kruskalwallis.csv", "H"), ("mc6_posthoc_pairwise.csv", "U")]:
    hits = sorted(Path(".").glob(f"**/{fn}"))
    hits = [h for h in hits if ".venv" not in str(h)]
    if not hits:
        checks.append({"item": fn, "status": "stored table not found"}); continue
    st = pd.read_csv(hits[0])
    mine = kw_tab.iloc[0]["H"] if key == "H" else post["U"]
    mx = (abs(float(st["H"].iloc[0]) - float(mine)) if key == "H"
          else float(np.max(np.abs(st["U"].values - post["U"].values))))
    checks.append({"item": fn, "path": str(hits[0]), f"max_abs_diff_{key}": round(mx, 4)})
chk = pd.DataFrame(checks)
chk.to_csv(OUT / "e6_C_consistency.csv", index=False)
print(chk.to_string(index=False))

json.dump({"seed": SEED, "B_perm": B_PERM, "B_boot": B_BOOT,
           "cluster_definition": "controller_address (lower-case); proxies without controller excluded",
           "exclusions": "UUPS-Opaque excluded from regressions; tx_count NaN excluded from B",
           "regressions": reg.to_dict("records"), "kruskal": kw_tab.to_dict("records"),
           "posthoc": post.to_dict("records"), "median_ci": desc.to_dict("records"),
           "consistency": checks},
          open(OUT / "e6_expected_outputs.json", "w"), indent=2, default=float)
print(f"\n-> {OUT}/")
