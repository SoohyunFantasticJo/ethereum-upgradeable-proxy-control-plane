"""Analyze recent activity windows and Beacon reference-interval alignment using frozen data."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, kendalltau

DATA = Path("data/processed")
OUT  = Path("outputs/cose")
OUT.mkdir(parents=True, exist_ok=True)


def gini(x):
    x = np.sort(np.asarray(x, float))
    x = x[x > 0]
    n = len(x)
    if n == 0:
        return np.nan
    return float((2 * np.arange(1, n + 1) - n - 1) @ x / (n * x.sum()))


def nakamoto(x, frac=0.5):
    x = np.sort(np.asarray(x, float))[::-1]
    if x.sum() <= 0:
        return None
    c = np.cumsum(x) / x.sum()
    return int(np.searchsorted(c, frac) + 1)


def head(t):
    print("\n" + "=" * 70)
    print(t)
    print("=" * 70)


# ════════════════════════════════════════════════════════
# Processing step.
# ════════════════════════════════════════════════════════
head("A3 —     MCE ")

risk = pd.read_parquet(DATA / "risk_metrics.parquet")
w  = pd.read_parquet(OUT / "a3_activity_windows.parquet")
cl = pd.read_parquet(OUT / "a3_activity_callers.parquet")
act = pd.read_parquet(DATA / "activity.parquet")

r = risk.copy()
r["addr"] = r["proxy_address"].str.lower()
w["addr"] = w["address"].str.lower()
cl["addr"] = cl["address"].str.lower()

r = r.merge(w[["addr", "tx_30d", "tx_90d", "tx_365d"]], on="addr", how="left")
r = r.merge(cl[["addr", "callers_30d", "callers_90d", "callers_365d"]],
            on="addr", how="left")
for c in ["tx_30d", "tx_90d", "tx_365d",
          "callers_30d", "callers_90d", "callers_365d"]:
    r[c] = r[c].fillna(0)

print(f"proxies {len(r):,}")
print(f" 365   : {(r['tx_365d'] > 0).sum():,} "
      f"({(r['tx_365d'] > 0).mean()*100:.1f}%)")
print(f"last 90 days: {(r['tx_90d'] > 0).sum():,} ({(r['tx_90d'] > 0).mean()*100:.1f}%)")
print(f"last 30 days: {(r['tx_30d'] > 0).sum():,} ({(r['tx_30d'] > 0).mean()*100:.1f}%)")

cov = pd.DataFrame([{
    "window": lbl, "n_active": int((r[c] > 0).sum()),
    "share_of_population": round(float((r[c] > 0).mean()), 4),
    "total_tx": int(r[c].sum()),
} for lbl, c in [("lifetime", "tx_count"), ("365d", "tx_365d"),
                 ("90d", "tx_90d"), ("30d", "tx_30d")]])
print("\n[A3-1] activity coverage by window")
print(cov.to_string(index=False))
cov.to_csv(OUT / "a3_window_coverage.csv", index=False)
    # Normalize caller-supplied paths before resolving artifact-relative locations.
def exposure(tx, callers):
    return np.log1p(tx) * np.log1p(callers)

r["exp_life"] = r["exposure_base"].fillna(0)
for lbl in ["365d", "90d", "30d"]:
    r[f"exp_{lbl}"] = exposure(r[f"tx_{lbl}"], r[f"callers_{lbl}"])

# Processing step.
r["csw"] = r["control_risk_observed"].fillna(0)
for lbl in ["life", "365d", "90d", "30d"]:
    r[f"mce_{lbl}"] = r["csw"] * r[f"exp_{lbl}"]

# controller-level aggregation
attr = r[r["controller_address"].notna()].copy()
grp = attr.groupby("controller_address")
agg = pd.DataFrame({
    "exp_life": grp["exp_life"].sum(),
    "exp_365d": grp["exp_365d"].sum(),
    "exp_90d":  grp["exp_90d"].sum(),
    "exp_30d":  grp["exp_30d"].sum(),
    "mce_life": grp["mce_life"].sum(),
    "mce_365d": grp["mce_365d"].sum(),
    "mce_90d":  grp["mce_90d"].sum(),
    "mce_30d":  grp["mce_30d"].sum(),
})
print(f"\ncontroller {len(agg):,}")

def rank_stats(a, b, label):
    m = (a > 0) | (b > 0)
    x, y = a[m], b[m]
    if len(x) < 10:
        return None
    sp = spearmanr(x, y).correlation
    kt = kendalltau(x, y).correlation
    rx = x.rank(ascending=False)
    ry = y.rank(ascending=False)
    top_x = set(rx.nsmallest(100).index)
    top_y = set(ry.nsmallest(100).index)
    shift = (rx - ry).abs()
    return {
        "comparison": label, "n_common": int(len(x)),
        "spearman": round(float(sp), 4),
        "kendall_tau": round(float(kt), 4),
        "top100_overlap": len(top_x & top_y),
        "median_shift": round(float(shift.median()), 1),
        "p90_shift": round(float(shift.quantile(0.9)), 1),
    }

print("\n[A3-2] MCE vs  ()")
rows = []
for lbl in ["life", "365d", "90d", "30d"]:
    s = rank_stats(agg[f"mce_{lbl}"], agg[f"exp_{lbl}"],
                   f"MCE({lbl}) vs exposure({lbl})")
    if s:
        rows.append(s)
        print(f"  {s['comparison']:34s} rho={s['spearman']:.4f}  "
              f"top100={s['top100_overlap']}  median_shift={s['median_shift']}")

print("\n[A3-3]   MCE  ")
for a, b in [("life", "365d"), ("life", "90d"), ("life", "30d"),
             ("365d", "90d"), ("90d", "30d")]:
    s = rank_stats(agg[f"mce_{a}"], agg[f"mce_{b}"], f"MCE({a}) vs MCE({b})")
    if s:
        rows.append(s)
        print(f"  {s['comparison']:34s} rho={s['spearman']:.4f}  "
              f"top100={s['top100_overlap']}  median_shift={s['median_shift']}")

pd.DataFrame(rows).to_csv(OUT / "a3_rank_similarity.csv", index=False)

print("\n[A3-4]  ")
conc = []
for lbl in ["life", "365d", "90d", "30d"]:
    for metric in ["exp", "mce"]:
        v = agg[f"{metric}_{lbl}"]
        v = v[v > 0]
        conc.append({
            "window": lbl, "metric": metric,
            "n_controllers": len(v),
            "gini": round(gini(v.values), 4),
            "nakamoto_50": nakamoto(v.values, 0.5),
            "top20_share": round(float(v.nlargest(20).sum() / v.sum()), 4),
        })
cdf = pd.DataFrame(conc)
print(cdf.to_string(index=False))
cdf.to_csv(OUT / "a3_concentration_by_window.csv", index=False)

# Processing step.
print("\n[A3-5] lifetime → 30  ")
m = (agg["mce_life"] > 0) | (agg["mce_30d"] > 0)
rl = agg.loc[m, "mce_life"].rank(ascending=False)
r30 = agg.loc[m, "mce_30d"].rank(ascending=False)
sh = rl - r30
up = sh[sh >= 100].index
dn = sh[sh <= -100].index
print(f"  100   {len(up):,}   {len(dn):,}")

def prof(addrs, label):
    sub = attr[attr["controller_address"].isin(addrs)]
    if not len(sub):
        return None
    return {
        "group": label, "n_controllers": len(addrs), "n_proxies": len(sub),
        "pct_eoa": round(float((sub["controller_type"] == "EOA").mean() * 100), 1),
        "median_tx_life": round(float(sub["tx_count"].median()), 1),
        "median_tx_30d": round(float(sub["tx_30d"].median()), 1),
        "pct_inactive_30d": round(float((sub["tx_30d"] == 0).mean() * 100), 1),
    }

profs = [p for p in [prof(up, "rank_up_100+ (recent-heavy)"),
                     prof(dn, "rank_down_100+ (legacy-heavy)"),
                     prof(agg.index, "all")] if p]
pdf = pd.DataFrame(profs)
print(pdf.to_string(index=False))
pdf.to_csv(OUT / "a3_rank_shift_profile.csv", index=False)

# Processing step.
dead = r[(r["tx_count"] > 0) & (r["tx_365d"] == 0)]
print(f"\n[A3-6]  365  : {len(dead):,}/{len(r):,} "
      f"({len(dead)/len(r)*100:.1f}%)")
print(f"   lifetime tx : {int(dead['tx_count'].sum()):,} "
      f"(overall {dead['tx_count'].sum()/r['tx_count'].sum()*100:.1f}%)")
pd.DataFrame([{
    "n_total": len(r),
    "n_inactive_365d": len(dead),
    "share": round(len(dead) / len(r), 4),
    "lifetime_tx_of_inactive": int(dead["tx_count"].sum()),
    "share_of_lifetime_tx": round(float(dead["tx_count"].sum() / r["tx_count"].sum()), 4),
}]).to_csv(OUT / "a3_inactive_proxies.csv", index=False)

r[["proxy_address", "controller_address", "controller_type",
   "tx_count", "tx_365d", "tx_90d", "tx_30d",
   "callers_365d", "callers_90d", "callers_30d",
   "exp_life", "exp_365d", "exp_90d", "exp_30d",
   "mce_life", "mce_365d", "mce_90d", "mce_30d"]].to_parquet(
    OUT / "a3_proxy_level_windows.parquet", index=False)

# ════════════════════════════════════════════════════════
# Processing step.
# ════════════════════════════════════════════════════════
head("A4 — Beacon    ")

ev = pd.read_parquet(OUT / "a4_beacon_all.parquet")
upg = pd.read_parquet(DATA / "upgrades.parquet")
cb = pd.read_parquet(DATA / "creation_blocks.parquet")

print(f" {len(ev):,}")
print(ev["event_kind"].value_counts().to_string())

ref = ev[ev["event_kind"] == "proxy_beacon_ref"].copy()
imp = ev[ev["event_kind"] == "beacon_impl_upgrade"].copy()
print(f"\nBeaconUpgraded   proxy: {ref['subject_address'].nunique():,}")
print(f"Upgraded   beacon:      {imp['subject_address'].nunique():,}")

# Processing step.
ref = ref.sort_values(["subject_address", "block_number"])
ref["block_number"] = ref["block_number"].astype("int64")
ref["ref_end"] = ref.groupby("subject_address")["block_number"].shift(-1).astype("float64")
ref["ref_end"] = ref["ref_end"].fillna(np.inf)
intervals = ref[["subject_address", "target_address",
                 "block_number", "ref_end"]].rename(
    columns={"subject_address": "proxy_address",
             "target_address": "beacon_address",
             "block_number": "ref_start"})
print(f"\n  {len(intervals):,}")

n_multi = (intervals.groupby("proxy_address").size() > 1).sum()
print(f" beacon 2   proxy: {n_multi:,}")

intervals.to_csv(OUT / "a4_beacon_reference_intervals.csv", index=False)

# Processing step.
cb["addr"] = cb["address"].str.lower()
ccol = "creation_block" if "creation_block" in cb.columns else cb.columns[1]
cmap = dict(zip(cb["addr"], cb[ccol]))

first_ref = intervals.groupby("proxy_address")["ref_start"].min()
cmp_rows = []
for p, rs in first_ref.items():
    cblk = cmap.get(p)
    if cblk is None:
        continue
    cmp_rows.append({"proxy_address": p, "creation_block": int(cblk),
                     "first_beacon_ref_block": int(rs),
                     "diff": int(rs) - int(cblk)})
cdf2 = pd.DataFrame(cmp_rows)
if len(cdf2):
    same = (cdf2["diff"] == 0).sum()
    print(f"\n[A4-1] creation block   (n={len(cdf2):,})")
    print(f"    ==  : {same:,} ({same/len(cdf2)*100:.1f}%)")
    print(f"  diff : median={cdf2['diff'].median():.0f}  "
          f"p90={cdf2['diff'].quantile(0.9):.0f}  max={cdf2['diff'].max():,}")
    cdf2.to_csv(OUT / "a4_creation_vs_first_ref.csv", index=False)

# Processing step.
print("\n[A4-2]     ")
bcn = upg[upg["via_beacon"].notna()].copy()
bcn["proxy_l"] = bcn["proxy_address"].str.lower()
bcn["beacon_l"] = bcn["via_beacon"].str.lower()

iv = intervals.groupby("proxy_address").agg(
    ref_start=("ref_start", "min"), ref_end=("ref_end", "max")).to_dict("index")

rows4 = []
for r_ in bcn.itertuples():
    lin = list(r_.lineage)
    n_all = len(lin)
    info = iv.get(r_.proxy_l)
    cblk = cmap.get(r_.proxy_l)
    if info:
        s, e = info["ref_start"], info["ref_end"]
        src = "beacon_event"
    elif cblk is not None:
        s, e = cblk, np.inf
        src = "creation_approx"
    else:
        rows4.append({"proxy_address": r_.proxy_address, "n_all": n_all,
                      "n_aligned": None, "source": "unresolved"})
        continue
    n_al = sum(1 for x in lin
               if x.get("block_number") and s <= x["block_number"] < e)
    rows4.append({"proxy_address": r_.proxy_address, "n_all": n_all,
                  "n_aligned": n_al, "source": src})

a4 = pd.DataFrame(rows4)
ok = a4[a4["n_aligned"].notna()]
print(f"   proxy {len(a4):,}    {len(ok):,}")
print(f"  source: {a4['source'].value_counts().to_dict()}")
print(f"\n     : {int(ok['n_all'].sum()):,}")
print(f"     : {int(ok['n_aligned'].sum()):,}")
drop = ok["n_all"].sum() - ok["n_aligned"].sum()
print(f"  : {int(drop):,} ({drop/ok['n_all'].sum()*100:.1f}%)")
print(f"\n  proxy upgrade_count : "
      f"{ok['n_all'].median():.0f} -> {ok['n_aligned'].median():.0f}")
a4.to_csv(OUT / "a4_aligned_upgrade_counts.csv", index=False)

pd.DataFrame([{
    "n_beacon_proxies": len(a4),
    "n_alignable": len(ok),
    "events_before_alignment": int(ok["n_all"].sum()),
    "events_after_alignment": int(ok["n_aligned"].sum()),
    "events_excluded": int(drop),
    "exclusion_rate": round(float(drop / ok["n_all"].sum()), 4),
    "median_count_before": float(ok["n_all"].median()),
    "median_count_after": float(ok["n_aligned"].median()),
    "proxies_with_multiple_beacons": int(n_multi),
}]).to_csv(OUT / "a4_alignment_summary.csv", index=False)

head(" ")
for f in sorted(OUT.glob("a3_*.csv")) + sorted(OUT.glob("a4_*.csv")):
    print(f"  {f.name}")
