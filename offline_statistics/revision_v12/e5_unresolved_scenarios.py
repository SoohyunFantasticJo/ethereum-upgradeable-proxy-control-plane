"""
Revision v12 — E5: unresolved-controller concentration as SCENARIOS (R1-2, R2-3)

Problem in v11 (cose_stage1.py A6-3)
  "lower bound" = every unresolved UUPS record is a new distinct controller
  "upper bound" = all unresolved records are one new controller
  Neither lets an unresolved record belong to an already observed controller,
  and resolved controllers are weighted by MCE while unresolved records are
  weighted by exposure_base (mixed weights).

This script
  - reproduces the v11 mixed-weight numbers (check)
  - uses ONE common weight per run: exposure_base, MCE (risk_metrics), MCE (a4rv2)
  - evaluates assignment scenarios
      S0 exclude unresolved (reported baseline)
      S1 each unresolved -> new distinct controller            (v11 "lower")
      S2 all unresolved  -> one new controller                 (v11 "upper")
      S3 all unresolved  -> largest existing controller
      S4 greedy: largest unresolved first -> currently smallest existing controller
      S5 uniform random existing controller      (B draws, mean and 2.5/97.5 pct)
      S6 size-proportional random existing controller (B draws)
  - Gini, HHI, Nakamoto-50, top-20 share for each
  Wording: these are sensitivity scenarios, not identification bounds.
  S3/S4 are constructed extremes for illustration; S4 is a heuristic, so the true
  minimum over all assignments can be lower.

Inputs : data/processed/risk_metrics.parquet, outputs/cose/a4rv2_proxy_level.parquet
Output : outputs/revision_v12/e5/
Run    : python revision_v12/e5_unresolved_scenarios.py
"""
from __future__ import annotations

import heapq
import json
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path("data/processed")
COSE = Path("outputs/cose")
OUT = Path("outputs/revision_v12/e5")
OUT.mkdir(parents=True, exist_ok=True)
SEED = 42
B = 200
UNRES_TYPE = "UUPS-Opaque"


def gini(x):  # identical to cose_stage1.py (zeros dropped)
    x = np.sort(np.asarray(x, float)); x = x[x > 0]; n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1) @ x / (n * x.sum())) if n else np.nan


def hhi(x):
    x = np.asarray(x, float); s = x.sum()
    return float(((x / s) ** 2).sum()) if s > 0 else np.nan


def nakamoto(x, f=0.5):
    x = np.sort(np.asarray(x, float))[::-1]
    return int(np.searchsorted(np.cumsum(x) / x.sum(), f) + 1) if x.sum() > 0 else None


def top_share(x, k=20):
    x = np.sort(np.asarray(x, float))[::-1]
    return float(x[:k].sum() / x.sum()) if x.sum() > 0 else np.nan


def stats(v):
    v = np.asarray(v, float); v = v[v > 0]
    return {"n_controllers": len(v), "gini": round(gini(v), 4), "hhi": round(hhi(v), 6),
            "nakamoto_50": nakamoto(v), "top20_share": round(top_share(v), 4)}


def greedy_smallest(base, u):
    h = [(w, i) for i, w in enumerate(base)]
    heapq.heapify(h)
    for w in sorted(u, reverse=True):
        s, i = heapq.heappop(h)
        heapq.heappush(h, (s + w, i))
    out = np.empty(len(base))
    for s, i in h:
        out[i] = s
    return out


def random_assign(base, u, p, rng):
    idx = rng.choice(len(base), size=len(u), p=p)
    return base + np.bincount(idx, weights=u, minlength=len(base))


def scenarios(base, u, label):
    base = np.asarray(base, float); u = np.asarray(u, float)
    base = base[base > 0]; u = u[u > 0]
    rows = [{"weight": label, "scenario": "S0 exclude unresolved (baseline)", **stats(base)},
            {"weight": label, "scenario": "S1 each unresolved = new distinct controller",
             **stats(np.concatenate([base, u]))},
            {"weight": label, "scenario": "S2 all unresolved = one new controller",
             **stats(np.concatenate([base, [u.sum()]]))}]
    b3 = base.copy(); b3[np.argmax(b3)] += u.sum()
    rows.append({"weight": label, "scenario": "S3 all unresolved -> largest existing", **stats(b3)})
    rows.append({"weight": label, "scenario": "S4 greedy -> smallest existing",
                 **stats(greedy_smallest(base, u))})
    rng = np.random.default_rng(SEED)
    for nm, p in [("S5 uniform random existing", None),
                  ("S6 size-proportional random existing", base / base.sum())]:
        g = np.array([gini(random_assign(base, u, p if p is not None
                                         else np.full(len(base), 1 / len(base)), rng))
                      for _ in range(B)])
        rows.append({"weight": label, "scenario": f"{nm} (B={B})",
                     "n_controllers": len(base), "gini": round(float(g.mean()), 4),
                     "gini_p2.5": round(float(np.percentile(g, 2.5)), 4),
                     "gini_p97.5": round(float(np.percentile(g, 97.5)), 4)})
    return rows


risk = pd.read_parquet(DATA / "risk_metrics.parquet")
unres = risk[risk["controller_type"] == UNRES_TYPE]
res = risk[risk["controller_address"].notna()]
print(f"risk {len(risk):,}  unresolved ({UNRES_TYPE}) {len(unres):,}  "
      f"resolved w/ controller {len(res):,}")
cov = {c: int(unres[c].notna().sum()) for c in ["exposure_base", "mce_lower_bound"]}
print("unresolved coverage:", cov)

# v11 reproduction (mixed weight: base = MCE, unresolved = exposure)
mce_grp = res.dropna(subset=["mce_lower_bound"]).groupby("controller_address")["mce_lower_bound"].sum()
exp_grp = res.dropna(subset=["exposure_base"]).groupby("controller_address")["exposure_base"].sum()
u_exp = unres["exposure_base"].fillna(0).values
v11 = scenarios(mce_grp.values, u_exp, "v11 MIXED (base MCE, unresolved exposure)")

rows = list(v11)
rows += scenarios(exp_grp.values, unres["exposure_base"].dropna().values, "exposure_base (common)")
rows += scenarios(mce_grp.values, unres["mce_lower_bound"].dropna().values, "MCE risk_metrics (common)")

a4 = pd.read_parquet(COSE / "a4rv2_proxy_level.parquet")
a4_res = a4[a4["controller_address"].notna()].dropna(subset=["mce_after"])
a4_un = a4[a4["controller_type"] == UNRES_TYPE]
rows += scenarios(a4_res.groupby("controller_address")["mce_after"].sum().values,
                  a4_un["mce_after"].dropna().values, "MCE a4rv2 (common)")

df = pd.DataFrame(rows)
df.to_csv(OUT / "e5_scenarios.csv", index=False)
pd.set_option("display.width", 220)
print(df.to_string(index=False))
json.dump({"unresolved_n": len(unres), "unresolved_coverage": cov, "seed": SEED, "B": B,
           "rows": rows}, open(OUT / "e5_summary.json", "w"), indent=2, default=str)
print(f"\n-> {OUT}/")
