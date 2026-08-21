"""
Report MIS rates (interface_break, unverified_new_impl) under TWO weightings,
to address double-counting introduced by propagating one beacon's lineage to
all proxies that share it.

  proxy-weighted   : every analyzed proxy counts once. This is the right unit
                     for "what fraction of proxies are EXPOSED to a risky
                     upgrade", but a single beacon upgrade shared by N proxies
                     is counted N times.

  unique-weighted  : collapse beacon-propagated proxies to their unique beacon
                     (one count per beacon lineage); non-beacon proxies count
                     individually. This is the right unit for "how often does an
                     upgrade ACTION break the interface", with no replication.

Both are legitimate and answer different questions; the paper should report both.
Writes outputs/tables/table_f_upgrade_risk.csv with both sets of figures plus
explicit denominators and population labels.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "tables"
OUT.mkdir(parents=True, exist_ok=True)


def main():
    mc = pd.read_parquet(PROC / "mis_components.parquet")
    mc["proxy_address"] = mc["proxy_address"].str.lower()
    upg = pd.read_parquet(PROC / "upgrades.parquet")
    upg["proxy_address"] = upg["proxy_address"].str.lower()
    mc = mc.merge(upg[["proxy_address", "via_beacon"]], on="proxy_address", how="left")

    # ---- proxy-weighted (every analyzed proxy) ----
    ib_judge = mc[mc["interface_break"].notna()]
    pw = {
        "interface_break_judgable_n": len(ib_judge),
        "interface_break_count": int((ib_judge["interface_break"] == 1.0).sum()),
        "interface_break_pct": float(ib_judge["interface_break"].mean() * 100),
        "unverified_n": int(mc["unverified_new_impl"].notna().sum()),
        "unverified_count": int((mc["unverified_new_impl"] == 1.0).sum()),
        "unverified_pct": float(mc["unverified_new_impl"].mean() * 100),
    }

    # ---- unique-weighted (collapse beacon proxies to unique beacon) ----
    # direct (non-beacon) proxies: keep each row
    direct = mc[mc["via_beacon"].isna()]
    # beacon-propagated: one representative row per beacon
    beacon = mc[mc["via_beacon"].notna()].drop_duplicates("via_beacon")
    uniq = pd.concat([direct, beacon], ignore_index=True)
    ib_judge_u = uniq[uniq["interface_break"].notna()]
    uw = {
        "interface_break_judgable_n": len(ib_judge_u),
        "interface_break_count": int((ib_judge_u["interface_break"] == 1.0).sum()),
        "interface_break_pct": float(ib_judge_u["interface_break"].mean() * 100),
        "unverified_n": int(uniq["unverified_new_impl"].notna().sum()),
        "unverified_count": int((uniq["unverified_new_impl"] == 1.0).sum()),
        "unverified_pct": float(uniq["unverified_new_impl"].mean() * 100),
    }

    # ---- beacon-only and direct-only breakdowns (for transparency) ----
    def stats(df):
        ibj = df[df["interface_break"].notna()]
        return (len(ibj), int((ibj["interface_break"] == 1.0).sum()),
                float(ibj["interface_break"].mean() * 100) if len(ibj) else float("nan"),
                int(df["unverified_new_impl"].notna().sum()),
                int((df["unverified_new_impl"] == 1.0).sum()),
                float(df["unverified_new_impl"].mean() * 100) if len(df) else float("nan"))

    d_ib_j, d_ib_c, d_ib_p, d_uv_n, d_uv_c, d_uv_p = stats(direct)
    b_all = mc[mc["via_beacon"].notna()]
    b_ib_j, b_ib_c, b_ib_p, b_uv_n, b_uv_c, b_uv_p = stats(b_all)
    b_ib_jU, b_ib_cU, b_ib_pU, b_uv_nU, b_uv_cU, b_uv_pU = stats(beacon)

    rows = [
        {"weighting": "proxy_weighted", "population": "all analyzed proxies (beacon lineage replicated per proxy)", **pw},
        {"weighting": "unique_weighted", "population": "direct proxies + one row per unique beacon", **uw},
        {"weighting": "direct_only", "population": "non-beacon proxies (direct Upgraded events)",
         "interface_break_judgable_n": d_ib_j, "interface_break_count": d_ib_c, "interface_break_pct": d_ib_p,
         "unverified_n": d_uv_n, "unverified_count": d_uv_c, "unverified_pct": d_uv_p},
        {"weighting": "beacon_proxy_weighted", "population": "beacon-propagated proxies (replicated)",
         "interface_break_judgable_n": b_ib_j, "interface_break_count": b_ib_c, "interface_break_pct": b_ib_p,
         "unverified_n": b_uv_n, "unverified_count": b_uv_c, "unverified_pct": b_uv_p},
        {"weighting": "beacon_unique", "population": "unique beacons only",
         "interface_break_judgable_n": b_ib_jU, "interface_break_count": b_ib_cU, "interface_break_pct": b_ib_pU,
         "unverified_n": b_uv_nU, "unverified_count": b_uv_cU, "unverified_pct": b_uv_pU},
    ]
    # carry global history context
    n_hist = len(upg)
    n_2plus = int((upg["upgrade_count"] >= 2).sum())
    out = pd.DataFrame(rows)
    out["proxies_with_history_total"] = n_hist
    out["upgraded_2plus_total"] = n_2plus
    out.to_csv(OUT / "table_f_upgrade_risk.csv", index=False)

    print("=== interface_break / unverified by weighting ===")
    for r in rows:
        print(f"[{r['weighting']}] interface_break "
              f"{r['interface_break_count']}/{r['interface_break_judgable_n']} "
              f"= {r['interface_break_pct']:.1f}% | "
              f"unverified {r['unverified_count']}/{r['unverified_n']} "
              f"= {r['unverified_pct']:.1f}%")
    print(f"\nWrote table_f_upgrade_risk.csv")


if __name__ == "__main__":
    main()
