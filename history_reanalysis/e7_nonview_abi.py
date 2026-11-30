"""
Revision v12 — E7: what the 49.0% interface-change result measures (Reviewer 2, comment 1)

Problem in v11
  The abstract calls the 49.0% (3,610 / 7,364) result a change in a non-view
  function. The code that produced it does not filter by stateMutability:
    src/history/abi_diff.py  selectors_from_abi()      -> mis_components.interface_break
    cose_a4_recompute_v2.py  ext_funcs()/pair_break()  -> Beacon-aligned ib_new
  (Table 13's transition analysis, expA2 mutating_sigs(), DOES exclude view/pure.)

What this script does (same histories, same assessability rule, two flag rules)
  ALL      : any externally-callable function removed  (= v11, reproduced as a check)
  NONVIEW  : any function that is not view/pure (and not constant) removed
  Availability of an implementation is ALWAYS decided by the ALL rule, so both
  rules are evaluated on exactly the same histories and transitions.

  1. population histories (abi_diff.py logic, verbatim)  -> proxy- and unique-weighted
     history-level and transition-level rates, by upgrade-count stratum
  2. getter-only cases: histories flagged by ALL but not NONVIEW, with examples
  3. Beacon-aligned ib_new (cose_a4_recompute_v2.py logic, verbatim) under both rules
  4. downstream: MIS / CSW / MCE, controller concentration, rank correlation,
     top-100 controller overlap — v11 values reproduced first

Inputs (read-only)
  data/processed/{upgrades,mis_components,risk_metrics,creation_blocks}.parquet
  data/raw/etherscan_abi/<addr>_abi.json
  outputs/cose/a4_beacon_reference_intervals.csv
  outputs/cose/a4rv2_proxy_level.parquet          (v11 published values, for checks)
Output
  outputs/revision_v12/e7/

Run from project root:
  python revision_v12/e7_nonview_abi.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from eth_utils import keccak
from scipy.stats import spearmanr

DATA = Path("data/processed")
ABI = Path("data/raw/etherscan_abi")
COSE = Path("outputs/cose")
OUT = Path("outputs/revision_v12/e7")
OUT.mkdir(parents=True, exist_ok=True)
MODES = ["all", "nonview"]
TOL = 1e-9


def head(t):
    print("\n" + "=" * 72); print(t); print("=" * 72)


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def gini(x):
    x = np.sort(np.asarray(x, float)); x = x[x > 0]; n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1) @ x / (n * x.sum())) if n else np.nan


def nakamoto(x, frac=0.5):
    x = np.sort(np.asarray(x, float))[::-1]
    return int(np.searchsorted(np.cumsum(x) / x.sum(), frac) + 1) if x.sum() > 0 else None


# ─────────────────────────────────────────────────────────────
# ABI helpers
# ─────────────────────────────────────────────────────────────
_raw: dict = {}
missing_cache_files = set()


def raw_abi(addr):
    """Cache read. Mirrors privilege_domains.get_abi (cache hit path) and
    cose_a4 load_abi: 'null'/empty -> None."""
    a = str(addr).lower()
    if a in _raw:
        return _raw[a]
    p = ABI / f"{a}_abi.json"
    v = None
    if p.exists():
        try:
            t = p.read_text().strip()
            if t and t != "null":
                d = json.loads(t)
                v = d if isinstance(d, list) else (d.get("abi") or d.get("ABI"))
                if isinstance(v, str):
                    v = json.loads(v)
        except Exception:
            v = None
    else:
        missing_cache_files.add(a)
    _raw[a] = v
    return v


def _ctype(i):
    t = i.get("type", "")
    if t.startswith("tuple"):
        return f"({','.join(_ctype(c) for c in i.get('components', []))}){t[5:]}"
    return t


def is_readonly(f):
    return f.get("stateMutability") in ("view", "pure") or f.get("constant") is True


def fn_sigs(abi, mode, drop_nameless=False):
    """Canonical signatures. mode='all' = v11 rule, 'nonview' = state-changing only."""
    out = {}
    for f in abi or []:
        if f.get("type") != "function":
            continue
        s = f"{f.get('name', '')}({','.join(_ctype(i) for i in f.get('inputs', []))})"
        if drop_nameless and s.startswith("("):
            continue
        if mode == "nonview" and is_readonly(f):
            continue
        out[s] = f.get("stateMutability") or ("view" if f.get("constant") else "")
    return out


def selectors(sigs):
    return {"0x" + keccak(text=s)[:4].hex() for s in sigs}


# ─────────────────────────────────────────────────────────────
# 1. population histories — abi_diff.py logic
# ─────────────────────────────────────────────────────────────
head("1. population histories (abi_diff.py logic)")
upg = pd.read_parquet(DATA / "upgrades.parquet")
upg["proxy_address"] = upg["proxy_address"].str.lower()
mis = pd.read_parquet(DATA / "mis_components.parquet")
mis["proxy_address"] = mis["proxy_address"].str.lower()
sub = upg[upg["proxy_address"].isin(set(mis["proxy_address"]))].drop_duplicates("proxy_address")
print(f"mis_components {len(mis):,}  matched histories {len(sub):,}")

hist_rows, examples = [], []
for r in sub.itertuples():
    impls = []
    for step in r.lineage:
        ni = step.get("new_impl") if isinstance(step, dict) else None
        if ni and isinstance(ni, str) and len(ni) == 42:
            impls.append(ni.lower())
    seq = []
    for a in impls:
        if not seq or seq[-1] != a:
            seq.append(a)

    rec = {"proxy_address": r.proxy_address, "via_beacon": r.via_beacon,
           "upgrade_count": r.upgrade_count, "n_impls": len(seq)}
    n_tr = 0           # abi_diff definition (prev available)
    n_tr_both = 0      # prev AND new available
    flags = {m: 0 for m in MODES}
    nflag = {m: 0 for m in MODES}
    flag_demote = 0    # history flagged by a state->view demotion only
    nflag_demote = 0
    prev = None        # {mode: sel set} of last implementation with a non-empty ALL set
    prev_impl = None
    for impl in seq:
        abi = raw_abi(impl)
        cur = {m: fn_sigs(abi, m) for m in MODES} if abi else {m: {} for m in MODES}
        cur_sel = {m: selectors(cur[m]) for m in MODES}
        avail = bool(cur_sel["all"])
        if prev is not None:
            n_tr += 1
            if avail:
                n_tr_both += 1
                # removal = selector absent from the WHOLE new ABI (cur_sel['all']),
                # per mode's source set. A state-changing fn demoted to view keeps its
                # selector in cur_sel['all'], so it is NOT a removal (fix: Reviewer v12).
                removed_all = prev["all"]["sel"] - cur_sel["all"]
                removed_nonview = prev["nonview"]["sel"] - cur_sel["all"]
                # demotion: was state-changing, selector still present, now read-only
                demoted = (prev["nonview"]["sel"] & cur_sel["all"]) - cur_sel["nonview"]
                for m, rem in [("all", removed_all), ("nonview", removed_nonview)]:
                    if rem:
                        flags[m] = 1
                        nflag[m] += 1
                if demoted:
                    flag_demote = 1
                    nflag_demote += 1
                if removed_all and not removed_nonview and len(examples) < 20:
                    gone = sorted(set(prev["all"]["sig"]) - set(cur["all"]))
                    examples.append({"proxy_address": r.proxy_address, "impl_old": prev_impl,
                                     "impl_new": impl,
                                     "removed_functions": "; ".join(
                                         f"{s} [{prev['all']['sig'][s] or 'n/a'}]" for s in gone[:12]),
                                     "n_removed": len(gone)})
        if avail:
            prev = {m: {"sel": cur_sel[m], "sig": cur[m]} for m in MODES}
            prev_impl = impl
    rec.update({"n_transitions": n_tr, "n_transitions_both_available": n_tr_both,
                "ib_all": float(flags["all"]) if n_tr else np.nan,
                "ib_nonview": float(flags["nonview"]) if n_tr else np.nan,
                "ib_demote": float(flag_demote) if n_tr else np.nan,
                "n_flag_tr_all": nflag["all"], "n_flag_tr_nonview": nflag["nonview"],
                "n_flag_tr_demote": nflag_demote})
    hist_rows.append(rec)

h = pd.DataFrame(hist_rows)
print(f"ABI cache files missing: {len(missing_cache_files):,} (treated as unavailable)")

# reproduction check against mis_components
chk = h.merge(mis[["proxy_address", "interface_break", "n_transitions"]],
              on="proxy_address", suffixes=("", "_v11"))
ib_eq = ((chk["ib_all"] == chk["interface_break"]) |
         (chk["ib_all"].isna() & chk["interface_break"].isna()))
nt_eq = chk["n_transitions"] == chk["n_transitions_v11"]
print(f"reproduction vs mis_components: interface_break match {ib_eq.mean()*100:.3f}% "
      f"({(~ib_eq).sum()} mismatches) | n_transitions match {nt_eq.mean()*100:.3f}%")
chk[~ib_eq | ~nt_eq].to_csv(OUT / "e7_repro_mismatches.csv", index=False)

# unique-weighted = direct + one row per beacon (upgrade_risk_weighting.py)
direct = h[h["via_beacon"].isna()]
beacon = h[h["via_beacon"].notna()].drop_duplicates("via_beacon")
uniq = pd.concat([direct, beacon], ignore_index=True)


def rates(df, label):
    j = df[df["ib_all"].notna()]
    out = {"weighting": label, "histories_assessable": len(j)}
    for m in MODES:
        k = int((j[f"ib_{m}"] == 1).sum()); lo, hi = wilson(k, len(j))
        out[f"hist_flag_{m}"] = k
        out[f"hist_pct_{m}"] = round(100 * k / len(j), 1) if len(j) else None
        out[f"hist_ci_{m}"] = f"[{100*lo:.1f}–{100*hi:.1f}%]"
    out["transitions_abi_diff_def"] = int(j["n_transitions"].sum())
    out["transitions_both_available"] = int(j["n_transitions_both_available"].sum())
    for m in MODES:
        k = int(j[f"n_flag_tr_{m}"].sum())
        out[f"tr_flag_{m}"] = k
        out[f"tr_pct_{m}_of_both_available"] = round(100 * k / out["transitions_both_available"], 1) \
            if out["transitions_both_available"] else None
    # with the fixed definition removed_nonview is a strict subset of removed_all,
    # so nonview-flag <= all-flag and getter_only = all-flagged & not nonview-flagged
    out["getter_only_histories"] = int(((j["ib_all"] == 1) & (j["ib_nonview"] == 0)).sum())
    out["nonview_not_subset_of_all"] = int(((j["ib_nonview"] == 1) & (j["ib_all"] == 0)).sum())  # must be 0
    out["hist_flag_demote_only"] = int(((j["ib_demote"] == 1) & (j["ib_nonview"] == 0)).sum())
    out["tr_flag_demote"] = int(j["n_flag_tr_demote"].sum())
    return out


tab = pd.DataFrame([rates(uniq, "unique_weighted (direct + 1 per beacon)"),
                    rates(h, "proxy_weighted"),
                    rates(direct, "direct_only"),
                    rates(beacon, "beacon_unique")])
tab.T.to_csv(OUT / "e7_table_all_vs_nonview.csv", header=False)
print(tab.T.to_string(header=False))

# strata by upgrade count (opportunity bias), unique-weighted
uniq["stratum"] = pd.cut(uniq["upgrade_count"], [1, 3, 9, np.inf], labels=["2–3", "4–9", "10+"])
st = []
for s, g in uniq[uniq["ib_all"].notna()].groupby("stratum", observed=True):
    st.append({"stratum": s, "n": len(g),
               "pct_all": round(100 * g["ib_all"].mean(), 1),
               "pct_nonview": round(100 * g["ib_nonview"].mean(), 1)})
st = pd.DataFrame(st); st.to_csv(OUT / "e7_strata.csv", index=False)
print("\n[strata, unique-weighted]"); print(st.to_string(index=False))

ex = pd.DataFrame(examples); ex.to_csv(OUT / "e7_getter_only_examples.csv", index=False)
print(f"\n[getter-only TRANSITION examples (removed functions all view/pure)] {len(ex)} saved (max 20)")
if len(ex):
    print(ex.head(5).to_string(index=False, max_colwidth=90))

# ─────────────────────────────────────────────────────────────
# 2. Beacon-aligned ib_new — cose_a4_recompute_v2.py logic
# ─────────────────────────────────────────────────────────────
head("2. Beacon-aligned interface_break (cose_a4_recompute_v2 logic)")
iv = pd.read_csv(COSE / "a4_beacon_reference_intervals.csv")
iv["proxy_address"] = iv["proxy_address"].str.lower()
ivmap = iv.groupby("proxy_address").agg(ref_start=("ref_start", "min"),
                                        ref_end=("ref_end", "max")).to_dict("index")
cb = pd.read_parquet(DATA / "creation_blocks.parquet")
ccol = "creation_block" if "creation_block" in cb.columns else cb.columns[1]
cmap = dict(zip(cb["address"].str.lower(), cb[ccol]))

_pair = {}


def pair_break(o, w):
    k = (o, w)
    if k not in _pair:
        ao, aw = raw_abi(o), raw_abi(w)
        if not ao or not aw:       # ext_funcs(None/[]) -> None
            _pair[k] = (None, None, False)
        else:
            so = {m: set(fn_sigs(ao, m, drop_nameless=True)) for m in MODES}
            sn = {m: set(fn_sigs(aw, m, drop_nameless=True)) for m in MODES}
            # removal measured against the WHOLE new ABI (sn['all']) for both modes,
            # so a state->view demotion is not counted as a non-view removal (v12 fix)
            _pair[k] = (bool(so["all"] - sn["all"]), bool(so["nonview"] - sn["all"]), True)
    return _pair[k]


brow = []
for r in upg[upg["via_beacon"].notna()].itertuples():
    p = r.proxy_address
    lin = sorted([x for x in list(r.lineage) if x.get("block_number")],
                 key=lambda x: x["block_number"])
    info = ivmap.get(p)
    if info:
        s, e = info["ref_start"], info["ref_end"]
    else:
        c = cmap.get(p)
        if c is None:
            continue
        s, e = c, np.inf
    impls = [x.get("new_impl") for x in lin if s <= x["block_number"] < e and x.get("new_impl")]
    n_ass = 0; nb = {m: 0 for m in MODES}
    for i in range(1, len(impls)):
        o, w = str(impls[i - 1]).lower(), str(impls[i]).lower()
        if o == w:
            continue
        ba, bn, ass = pair_break(o, w)
        if ass:
            n_ass += 1; nb["all"] += int(ba); nb["nonview"] += int(bn)
    brow.append({"proxy_address": p, "n_ass_b": n_ass,
                 "ibb_all": (1.0 if nb["all"] else 0.0) if n_ass else np.nan,
                 "ibb_nonview": (1.0 if nb["nonview"] else 0.0) if n_ass else np.nan})
bdf = pd.DataFrame(brow).drop_duplicates("proxy_address")

pub = pd.read_parquet(COSE / "a4rv2_proxy_level.parquet")
pub["proxy_l"] = pub["proxy_address"].str.lower()
risk = pd.read_parquet(DATA / "risk_metrics.parquet",
                       columns=["proxy_address", "cci_a", "glr", "pbs"])
risk["proxy_l"] = risk["proxy_address"].str.lower()
w = pub.merge(risk[["proxy_l", "cci_a", "glr", "pbs"]], on="proxy_l", how="left")
w = w.merge(h[["proxy_address", "ib_all", "ib_nonview"]].rename(columns={"proxy_address": "proxy_l"}),
            on="proxy_l", how="left")
w = w.merge(bdf.rename(columns={"proxy_address": "proxy_l"}), on="proxy_l", how="left")
for m in MODES:
    w[f"ibn_{m}"] = np.where(w[f"ibb_{m}"].notna(), w[f"ibb_{m}"], w[f"ib_{m}"])

d_ib = (w["ibn_all"].fillna(-1) - w["ib_new"].fillna(-1)).abs()
print(f"ib_new reproduction (ALL vs published): {(d_ib > TOL).sum()} mismatches / {len(w):,}")

# ─────────────────────────────────────────────────────────────
# 3. downstream MIS / CSW / MCE
# ─────────────────────────────────────────────────────────────
head("3. downstream MIS / CSW / MCE")
for m in MODES:
    w[f"mis_{m}"] = w[["ufp_new", f"ibn_{m}", "unverified_new_impl"]].max(axis=1, skipna=True)
    w[f"csw_{m}"] = w[["cci_a", "glr", "pbs", f"mis_{m}"]].max(axis=1, skipna=True)
    w[f"mce_{m}"] = w["exposure_base"] * w[f"csw_{m}"]

repro = {c: float((w[f"{c}_all"] - w[f"{c}_after"]).abs().max())
         for c in ["mis", "csw", "mce"]}
print("max diff ALL vs published a4rv2:", {k: f"{v:.2e}" for k, v in repro.items()})

ib_known = w.dropna(subset=["ibn_all"])
down = {
    "proxies": len(w),
    "ib_assessable": len(ib_known),
    "ib_mean_all": round(float(ib_known["ibn_all"].mean()), 4),
    "ib_mean_nonview": round(float(ib_known["ibn_nonview"].mean()), 4),
    "ib_flipped_1_to_0": int(((ib_known["ibn_all"] == 1) & (ib_known["ibn_nonview"] == 0)).sum()),
    "mis_changed": int((w["mis_all"] - w["mis_nonview"]).abs().gt(TOL).sum()),
    "csw_changed": int((w["csw_all"] - w["csw_nonview"]).abs().gt(TOL).sum()),
    "csw_at_1_all": int((w["csw_all"] >= 0.999).sum()),
    "csw_at_1_nonview": int((w["csw_nonview"] >= 0.999).sum()),
}
cs = w.dropna(subset=["csw_all"])
down["csw_at_1_pct_all"] = round(100 * (cs["csw_all"] >= 0.999).mean(), 1)
down["csw_at_1_pct_nonview"] = round(100 * (cs["csw_nonview"] >= 0.999).mean(), 1)
pr = w.dropna(subset=["mce_all", "mce_nonview"])
down["proxy_mce_spearman"] = round(float(spearmanr(pr["mce_all"], pr["mce_nonview"]).correlation), 6)

at = w[w["controller_address"].notna()]
g = {m: at.groupby("controller_address")[f"mce_{m}"].sum() for m in MODES}
for m in MODES:
    v = g[m][g[m] > 0]
    down[f"ctrl_gini_{m}"] = round(gini(v.values), 4)
    down[f"ctrl_nakamoto50_{m}"] = nakamoto(v.values)
com = g["all"].index.intersection(g["nonview"].index)
down["ctrl_mce_spearman"] = round(float(spearmanr(g["all"][com], g["nonview"][com]).correlation), 6)
t_all = set(g["all"].nlargest(100).index); t_nv = set(g["nonview"].nlargest(100).index)
down["ctrl_top100_overlap"] = len(t_all & t_nv)
dd = pd.DataFrame([down]).T
dd.to_csv(OUT / "e7_downstream.csv", header=False)
print(dd.to_string(header=False))

w[["proxy_address", "proxy_type", "controller_address", "ib_new", "ibn_all", "ibn_nonview",
   "mis_all", "mis_nonview", "csw_all", "csw_nonview", "mce_all", "mce_nonview"]] \
    .to_parquet(OUT / "e7_proxy_level.parquet", index=False)
h.to_parquet(OUT / "e7_history_level.parquet", index=False)
json.dump({"reproduction_max_diff": repro,
           "ib_mismatch_vs_mis_components": int((~ib_eq).sum()),
           "ib_new_mismatch_vs_published": int((d_ib > TOL).sum()),
           "missing_abi_cache_files": len(missing_cache_files),
           "table": tab.to_dict("records"), "downstream": down},
          open(OUT / "e7_summary.json", "w"), indent=2, default=str)
print(f"\n-> {OUT}/")
