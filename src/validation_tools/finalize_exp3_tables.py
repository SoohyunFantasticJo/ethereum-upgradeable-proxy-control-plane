"""Regenerate final source/RPC address-comparison tables from frozen outputs."""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DECIDABLE = ["SAME_ADDRESS", "DIFFERENT_ADDRESS"]
EXCLUDED = ["UPGRADE_CONTROLLER_UNRESOLVED", "NOT_OWNER_AUTHORIZED_UUPS"]

EXPECT_PROXY = {
    "Transparent": (65, 50, 115),
    "UUPS": (63, 0, 63),
    "Beacon": (2, 0, 2),
}
EXPECT_DOMAIN = {
    "Ownership_Role": (179, 129),
    "Treasury": (41, 33),
    "Pause": (39, 28),
    "Mint_Burn": (37, 25),
    "Fee_Parameter": (16, 11),
    "Oracle": (6, 5),
    "Bridge_Message": (4, 3),
}


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package-root", default=None,
                    help="package .      ")
    args = ap.parse_args()

    if args.package_root:
        root = Path(args.package_root)
    else:
        # Processing step.
        here = Path(__file__).resolve().parent
        root = here.parent.parent
    exp = root / "experiments"

    src_addr = exp / "exp3_independent_address_recheck_189.csv"
    src_fn = exp / "exp3v3_function_level.csv"
    for p in (src_addr, src_fn):
        if not p.exists():
            print(f"[]   : {p}", file=sys.stderr)
            sys.exit(2)

    r = pd.read_csv(src_addr)
    f = pd.read_csv(src_fn)

    # Processing step.
    rows = []
    failures = []
    for pt in ["Transparent", "UUPS", "Beacon"]:
        sub = r[(r["proxy_type"] == pt) & (r["address_verdict"].isin(DECIDABLE))]
        same = int((sub["address_verdict"] == "SAME_ADDRESS").sum())
        diff = int((sub["address_verdict"] == "DIFFERENT_ADDRESS").sum())
        n = len(sub)
        lo, hi = wilson(same, n)
        rows.append({
            "proxy_type": pt, "decidable": n,
            "same_address": same, "different_address": diff,
            "same_rate": round(same / n, 6) if n else None,
            "wilson_ci_low": round(lo, 6) if n else None,
            "wilson_ci_high": round(hi, 6) if n else None,
        })
        if pt in EXPECT_PROXY:
            e_same, e_diff, e_n = EXPECT_PROXY[pt]
            if (same, diff, n) != (e_same, e_diff, e_n):
                failures.append(f"proxy_type {pt}:  ({same},{diff},{n}) !=  ({e_same},{e_diff},{e_n})")

    tot_sub = r[r["address_verdict"].isin(DECIDABLE)]
    t_same = int((tot_sub["address_verdict"] == "SAME_ADDRESS").sum())
    t_diff = int((tot_sub["address_verdict"] == "DIFFERENT_ADDRESS").sum())
    t_n = len(tot_sub)
    lo, hi = wilson(t_same, t_n)
    rows.append({
        "proxy_type": "TOTAL", "decidable": t_n,
        "same_address": t_same, "different_address": t_diff,
        "same_rate": round(t_same / t_n, 6),
        "wilson_ci_low": round(lo, 6), "wilson_ci_high": round(hi, 6),
    })
    if (t_same, t_diff, t_n) != (130, 50, 180):
        failures.append(f"TOTAL:  ({t_same},{t_diff},{t_n}) !=  (130,50,180)")

    if failures:
        print("[]  disagreements", file=sys.stderr)
        for x in failures:
            print(f"  {x}", file=sys.stderr)
        sys.exit(3)

    out1 = exp / "exp3_address_by_proxy_type_final.csv"
    pd.DataFrame(rows).to_csv(out1, index=False)
    print("=== Table: proxy type address verdicts ===")
    print(pd.DataFrame(rows).to_string(index=False))

    excl = r[r["address_verdict"].isin(EXCLUDED)]["address_verdict"].value_counts()
    print(f"\n : {excl.to_dict()}")

    # Processing step.
    own = f[f["gating_kind"] == "OWNER"][["impl", "domain"]].drop_duplicates()
    m = own.merge(r[["impl", "address_verdict"]], on="impl", how="inner")
    dec = m[m["address_verdict"].isin(DECIDABLE)]

    drows = []
    dfail = []
    for dom, g in dec.groupby("domain"):
        same = int((g["address_verdict"] == "SAME_ADDRESS").sum())
        diff = int((g["address_verdict"] == "DIFFERENT_ADDRESS").sum())
        n = len(g)
        lo, hi = wilson(same, n)
        drows.append({
            "domain": dom,
            "decidable_unique_implementations": n,
            "same_address": same, "different_address": diff,
            "same_rate": round(same / n, 6),
            "wilson_ci_low": round(lo, 6), "wilson_ci_high": round(hi, 6),
            "interpretation": "exploratory" if n >= 20 else "small_sample_no_comparison",
        })
        if dom in EXPECT_DOMAIN:
            e_n, e_same = EXPECT_DOMAIN[dom]
            if (n, same) != (e_n, e_same):
                dfail.append(f"domain {dom}:  ({n},{same}) !=  ({e_n},{e_same})")

    if dfail:
        print("[] domain  disagreements", file=sys.stderr)
        for x in dfail:
            print(f"  {x}", file=sys.stderr)
        sys.exit(3)

    ddf = pd.DataFrame(drows).sort_values(
        "decidable_unique_implementations", ascending=False)
    out2 = exp / "exp3_domain_by_address_recheck_final.csv"
    ddf.to_csv(out2, index=False)
    print("\n=== Table: domain address verdicts ===")
    print(ddf.to_string(index=False))
    print("\n:       .")

    print(f"\n:\n  {out1}\n  {out2}")


if __name__ == "__main__":
    main()
