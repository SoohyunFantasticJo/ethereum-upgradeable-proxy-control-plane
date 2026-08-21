"""Recompute Beacon time-alignment sensitivities using the original pipeline equations and verify that unaffected non-Beacon records reproduce the frozen baseline."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

DATA = Path("data/processed")
OUT  = Path("outputs/cose")
ABI  = Path("data/raw/etherscan_abi")
OUT.mkdir(parents=True, exist_ok=True)

END_DATE = pd.Timestamp(os.environ.get("END_DATE", "2026-06-11"), tz="UTC")
MIS_COLS = ["upgrade_frequency_percentile", "interface_break",
            "storage_risk", "unverified_new_impl"]
RISK_COLS = ["cci_a", "glr", "pbs", "mis_observed"]


def head(t):
    print("\n" + "=" * 72); print(t); print("=" * 72)


def gini(x):
    x = np.sort(np.asarray(x, float)); x = x[x > 0]
    n = len(x)
    return float((2*np.arange(1, n+1) - n - 1) @ x / (n * x.sum())) if n else np.nan


def nakamoto(x, frac=0.5):
    x = np.sort(np.asarray(x, float))[::-1]
    if x.sum() <= 0: return None
    return int(np.searchsorted(np.cumsum(x)/x.sum(), frac) + 1)


def hhi(x):
    x = np.asarray(x, float); s = x.sum()
    return float(((x/s)**2).sum()) if s > 0 else np.nan


# ── ABI ──────────────────────────────────────────────────
_abi = {}

def load_abi(a):
    a = str(a).lower()
    if a in _abi: return _abi[a]
    p = ABI / f"{a}_abi.json"
    v = None
    if p.exists():
        try:
            d = json.loads(p.read_text())
            v = d if isinstance(d, list) else (d.get("abi") or d.get("ABI"))
            if isinstance(v, str): v = json.loads(v)
        except Exception:
            v = None
    _abi[a] = v
    return v


def canon(f):
    def ts(i):
        t = i.get("type", "")
        if t.startswith("tuple"):
            return f"({','.join(ts(c) for c in i.get('components', []))}){t[5:]}"
        return t
    return f"{f.get('name','')}({','.join(ts(i) for i in f.get('inputs', []))})"


def ext_funcs(abi):
    """abi_diff.py : externally-callable  """
    if not abi: return None
    out = set()
    for f in abi:
        if f.get("type") != "function": continue
        s = canon(f)
        if s and not s.startswith("("): out.add(s)
    return out


_pair = {}

def pair_break(o, w):
    """(broke, assessable) — old  whether a function present in the old ABI disappeared from the new ABI"""
    k = (o, w)
    if k in _pair: return _pair[k]
    so, sn = ext_funcs(load_abi(o)), ext_funcs(load_abi(w))
    if so is None or sn is None:
        _pair[k] = (None, False)
    else:
        _pair[k] = (bool(so - sn), True)
    return _pair[k]


# Processing step.
head("")
risk = pd.read_parquet(DATA / "risk_metrics.parquet")
upg  = pd.read_parquet(DATA / "upgrades.parquet")
mis  = pd.read_parquet(DATA / "mis_components.parquet")
iv   = pd.read_csv(OUT / "a4_beacon_reference_intervals.csv")
cb   = pd.read_parquet(DATA / "creation_blocks.parquet")

upg["proxy_l"] = upg["proxy_address"].str.lower()
cb["addr"] = cb["address"].str.lower()
ccol = "creation_block" if "creation_block" in cb.columns else cb.columns[1]
cmap = dict(zip(cb["addr"], cb[ccol]))
ivmap = iv.groupby("proxy_address").agg(
    ref_start=("ref_start", "min"), ref_end=("ref_end", "max")).to_dict("index")

print(f"risk {len(risk):,}  upgrades {len(upg):,}  mis {len(mis):,}")
print(f"END_DATE = {END_DATE.date()}")

# ══════════════════════════════════════════════════════════
# Processing step.
# ══════════════════════════════════════════════════════════
head("0.   verification")

first = pd.to_datetime(upg["first_upgrade_ts"], utc=True)
ay = ((END_DATE - first).dt.total_seconds() / (365.25*24*3600)).clip(lower=1e-6)
upg["uf_repro"] = upg["upgrade_count"] / ay
upg["ufp_repro"] = upg["uf_repro"].rank(method="average", pct=True)

chk = risk[["proxy_address", "upgrade_frequency_percentile"]].copy()
chk["proxy_l"] = chk["proxy_address"].str.lower()
chk = chk.merge(upg[["proxy_l", "ufp_repro"]], on="proxy_l", how="left")
both = chk.dropna(subset=["upgrade_frequency_percentile", "ufp_repro"])
diff = (both["upgrade_frequency_percentile"] - both["ufp_repro"]).abs()
print(f"percentile : n={len(both):,}  max diff={diff.max():.6f}  "
      f"mean diff={diff.mean():.8f}")
if diff.max() > 1e-6:
    print("[] percentile  .  .")
    sys.exit(3)
print("  OK")

m = mis.copy(); m["proxy_l"] = m["proxy_address"].str.lower()
v = risk.copy(); v["proxy_l"] = v["proxy_address"].str.lower()
v = v.merge(m[["proxy_l", "interface_break", "unverified_new_impl"]],
            on="proxy_l", how="left", suffixes=("", "_m"))
v = v.merge(upg[["proxy_l", "ufp_repro"]], on="proxy_l", how="left")
v["storage_risk"] = np.nan
v["ufp_use"] = v["ufp_repro"]
tmp = v[["ufp_use", "interface_break", "storage_risk", "unverified_new_impl"]]
v["mis_repro"] = tmp.max(axis=1, skipna=True)
cm = v.dropna(subset=["mis_observed", "mis_repro"])
d2 = (cm["mis_observed"] - cm["mis_repro"]).abs()
print(f"MIS : n={len(cm):,}  max diff={d2.max():.6f}")
if d2.max() > 1e-6:
    print("[] MIS  .")
    sys.exit(3)
print("  OK")

tmp2 = v[["cci_a", "glr", "pbs", "mis_repro"]].rename(
    columns={"mis_repro": "mis_observed"})
v["csw_repro"] = tmp2.max(axis=1, skipna=True)
cc = v.dropna(subset=["control_risk_observed", "csw_repro"])
d3 = (cc["control_risk_observed"] - cc["csw_repro"]).abs()
print(f"CSW : n={len(cc):,}  max diff={d3.max():.6f}")
if d3.max() > 1e-6:
    print("[] CSW  .")
    sys.exit(3)
print("  OK —   verification ")

# ══════════════════════════════════════════════════════════
# Processing step.
# ══════════════════════════════════════════════════════════
head("1. Beacon lineage  ")

bcn = upg[upg["via_beacon"].notna()].copy()
rows = []
for r in bcn.itertuples():
    lin = sorted([x for x in list(r.lineage) if x.get("block_number")],
                 key=lambda x: x["block_number"])
    info = ivmap.get(r.proxy_l)
    if info:
        s, e = info["ref_start"], info["ref_end"]; src = "beacon_event"
    else:
        c = cmap.get(r.proxy_l)
        if c is None:
            rows.append({"proxy_l": r.proxy_l, "source": "unresolved"}); continue
        s, e = c, np.inf; src = "creation_approx"

    kept = [x for x in lin if s <= x["block_number"] < e]
    impls = [x.get("new_impl") for x in kept if x.get("new_impl")]

    n_brk = n_ass = 0
    for i in range(1, len(impls)):
        o, w = str(impls[i-1]).lower(), str(impls[i]).lower()
        if o == w: continue
        brk, ass = pair_break(o, w)
        if ass:
            n_ass += 1
            if brk: n_brk += 1

    ts = [x.get("block_timestamp") or x.get("timestamp") for x in kept]
    ts = [t for t in ts if t]
    rows.append({
        "proxy_l": r.proxy_l, "source": src,
        "upgrade_count_new": len(kept),
        "first_ts_new": min(ts) if ts else None,
        "n_assessable_new": n_ass, "n_breaking_new": n_brk,
        "interface_break_new": (1.0 if n_brk > 0 else 0.0) if n_ass > 0 else np.nan,
    })

bnew = pd.DataFrame(rows)
print(f" {len(bnew):,}  source={bnew['source'].value_counts().to_dict()}")
print(f" impl  {len(_pair):,}   {sum(1 for x in _pair.values() if x[1]):,}")

has_ts = bnew["first_ts_new"].notna().sum() if "first_ts_new" in bnew else 0
print(f"first_upgrade_ts  : {has_ts:,}")
if has_ts == 0:
    print("  [] lineage timestamp  first_upgrade_ts   .")
    print("         block_number .")

# ══════════════════════════════════════════════════════════
# Processing step.
# ══════════════════════════════════════════════════════════
head("2. upgrade_frequency ")

u2 = upg.merge(bnew, on="proxy_l", how="left")
u2["uc_new"] = np.where(u2["upgrade_count_new"].notna(),
                        u2["upgrade_count_new"], u2["upgrade_count"])

# Processing step.
if "first_ts_new" in u2.columns and u2["first_ts_new"].notna().any():
    ft = pd.to_datetime(u2["first_ts_new"], utc=True, errors="coerce")
    u2["first_new"] = ft.fillna(pd.to_datetime(u2["first_upgrade_ts"], utc=True))
else:
    u2["first_new"] = pd.to_datetime(u2["first_upgrade_ts"], utc=True)

ay2 = ((END_DATE - u2["first_new"]).dt.total_seconds()
       / (365.25*24*3600)).clip(lower=1e-6)
u2["uf_new"] = u2["uc_new"] / ay2
u2["ufp_new"] = u2["uf_new"].rank(method="average", pct=True)

b = u2[u2["upgrade_count_new"].notna()]
print(f"Beacon {len(b):,}")
print(f"  upgrade_count  {int(b['upgrade_count'].sum()):,} -> "
      f"{int(b['uc_new'].sum()):,}")
print(f"  frequency  {b['uf_repro'].median():.4f} -> {b['uf_new'].median():.4f}")

cu = u2.dropna(subset=["ufp_repro", "ufp_new"])
dd = (cu["ufp_new"] - cu["ufp_repro"]).abs()
print(f"\npercentile overall  {cu['ufp_repro'].mean():.4f} -> {cu['ufp_new'].mean():.4f}")
print(f"     {dd.median():.4f}  p90 {dd.quantile(0.9):.4f}")

pd.DataFrame([{
    "scope": "beacon", "n": len(b),
    "count_before": int(b["upgrade_count"].sum()),
    "count_after": int(b["uc_new"].sum()),
    "freq_median_before": round(float(b["uf_repro"].median()), 4),
    "freq_median_after": round(float(b["uf_new"].median()), 4),
}, {
    "scope": "all", "n": len(u2),
    "count_before": int(u2["upgrade_count"].sum()),
    "count_after": int(u2["uc_new"].sum()),
    "pctile_mean_before": round(float(cu["ufp_repro"].mean()), 4),
    "pctile_mean_after": round(float(cu["ufp_new"].mean()), 4),
}]).to_csv(OUT / "a4rv2_upgrade_frequency.csv", index=False)

# ══════════════════════════════════════════════════════════
# Processing step.
# ══════════════════════════════════════════════════════════
head("3. MIS / CSW / MCE")

w = risk.copy()
w["proxy_l"] = w["proxy_address"].str.lower()
w = w.merge(m[["proxy_l", "interface_break", "unverified_new_impl"]],
            on="proxy_l", how="left", suffixes=("", "_m"))
w = w.merge(u2[["proxy_l", "ufp_repro", "ufp_new", "interface_break_new",
                "uc_new"]], on="proxy_l", how="left")
w["storage_risk"] = np.nan

w["ib_new"] = np.where(w["interface_break_new"].notna(),
                       w["interface_break_new"], w["interface_break"])

def mis_of(df, ufp_col, ib_col):
    return df[[ufp_col, ib_col, "storage_risk", "unverified_new_impl"]].max(
        axis=1, skipna=True)

w["mis_before"] = mis_of(w, "ufp_repro", "interface_break")
w["mis_after"]  = mis_of(w, "ufp_new", "ib_new")

def csw_of(df, mis_col):
    return df[["cci_a", "glr", "pbs", mis_col]].max(axis=1, skipna=True)

w["csw_before"] = csw_of(w, "mis_before")
w["csw_after"]  = csw_of(w, "mis_after")
w["mce_before"] = w["exposure_base"] * w["csw_before"]
w["mce_after"]  = w["exposure_base"] * w["csw_after"]

ibv = w.dropna(subset=["interface_break"])
ibb = w[w["interface_break_new"].notna()]
print(f"interface_break (Beacon, n={len(ibb):,}): "
      f"{ibb['interface_break'].mean():.4f} -> {ibb['ib_new'].mean():.4f}")
print(f"interface_break (overall, n={len(ibv):,}): "
      f"{ibv['interface_break'].mean():.4f} -> "
      f"{w.dropna(subset=['ib_new'])['ib_new'].mean():.4f}")

cs = w.dropna(subset=["csw_before", "csw_after"])
n0 = int((cs["csw_before"] >= 0.999).sum())
n1 = int((cs["csw_after"] >= 0.999).sum())
print(f"\nCSW = 1.0: {n0:,} ({n0/len(cs)*100:.1f}%) -> {n1:,} ({n1/len(cs)*100:.1f}%)")
print(f"CSW : {cs['csw_before'].mean():.4f} -> {cs['csw_after'].mean():.4f}")

for c, path in [
    (pd.DataFrame([{
        "n": len(ibb), "scope": "beacon",
        "mean_before": round(float(ibb["interface_break"].mean()), 4),
        "mean_after": round(float(ibb["ib_new"].mean()), 4)},
        {"n": len(ibv), "scope": "all",
         "mean_before": round(float(ibv["interface_break"].mean()), 4),
         "mean_after": round(float(w.dropna(subset=["ib_new"])["ib_new"].mean()), 4)}]),
     "a4rv2_interface_break.csv"),
    (pd.DataFrame([{
        "n": len(cs),
        "csw_at_max_before": n0, "rate_before": round(n0/len(cs), 4),
        "csw_at_max_after": n1, "rate_after": round(n1/len(cs), 4),
        "mean_before": round(float(cs["csw_before"].mean()), 4),
        "mean_after": round(float(cs["csw_after"].mean()), 4)}]),
     "a4rv2_csw.csv"),
]:
    c.to_csv(OUT / path, index=False)

# ══════════════════════════════════════════════════════════
# Processing step.
# ══════════════════════════════════════════════════════════
head("4. ")

at = w[w["controller_address"].notna()]
gb = at.groupby("controller_address")["mce_before"].sum()
ga = at.groupby("controller_address")["mce_after"].sum()
ge = at.groupby("controller_address")["exposure_base"].sum()

rows4 = []
for lbl, s in [("MCE (before)", gb), ("MCE (after A4)", ga), ("exposure", ge)]:
    v_ = s[s > 0]
    rows4.append({"metric": lbl, "n_controllers": len(v_),
                  "gini": round(gini(v_.values), 4),
                  "hhi": round(hhi(v_.values), 6),
                  "nakamoto_50": nakamoto(v_.values, 0.5),
                  "top20_share": round(float(v_.nlargest(20).sum()/v_.sum()), 4)})
cdf = pd.DataFrame(rows4)
print(cdf.to_string(index=False))
cdf.to_csv(OUT / "a4rv2_concentration.csv", index=False)

com = gb.index.intersection(ga.index)
rho = spearmanr(gb[com], ga[com]).correlation
print(f"\nMCE  : {rho:.4f}")

# ══════════════════════════════════════════════════════════
# Processing step.
# ══════════════════════════════════════════════════════════
head("5. ")
summ = pd.DataFrame([{
    "beacon_proxies": int(bnew["source"].isin(["beacon_event","creation_approx"]).sum()),
    "beacon_events_before": int(b["upgrade_count"].sum()),
    "beacon_events_after": int(b["uc_new"].sum()),
    "beacon_exclusion_rate": round(1 - b["uc_new"].sum()/b["upgrade_count"].sum(), 4),
    "impl_pairs_evaluated": len(_pair),
    "ib_beacon_before": round(float(ibb["interface_break"].mean()), 4),
    "ib_beacon_after": round(float(ibb["ib_new"].mean()), 4),
    "ib_all_before": round(float(ibv["interface_break"].mean()), 4),
    "ib_all_after": round(float(w.dropna(subset=["ib_new"])["ib_new"].mean()), 4),
    "csw_max_rate_before": round(n0/len(cs), 4),
    "csw_max_rate_after": round(n1/len(cs), 4),
    "gini_before": round(gini(gb[gb>0].values), 4),
    "gini_after": round(gini(ga[ga>0].values), 4),
    "nakamoto50_before": nakamoto(gb[gb>0].values, 0.5),
    "nakamoto50_after": nakamoto(ga[ga>0].values, 0.5),
    "mce_rank_spearman": round(float(rho), 4),
}])
print(summ.T.to_string())
summ.to_csv(OUT / "a4rv2_summary.csv", index=False)

w[["proxy_address", "proxy_type", "controller_address", "controller_type",
   "upgrade_count", "uc_new", "ufp_repro", "ufp_new",
   "interface_break", "ib_new", "unverified_new_impl",
   "mis_before", "mis_after", "csw_before", "csw_after",
   "exposure_base", "mce_before", "mce_after"]].to_parquet(
    OUT / "a4rv2_proxy_level.parquet", index=False)

head("")
for f in sorted(OUT.glob("a4rv2_*")):
    print(f"  {f.name}")
