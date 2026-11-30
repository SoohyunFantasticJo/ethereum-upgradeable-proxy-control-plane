"""Reaggregate retained, already adjudicated E13 case tables without making network requests."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

COLUMNS = ("proxy_address", "pattern", "verdict_v2", "cls", "first_address", "final_address", "mce_lower_bound")
CASE_COLUMNS = ("proxy_address", "authority_confirmed", "any_refuted")
STRATA = {
    "transparent-wrapper-hop": "transparent_wrapper",
    "transparent-direct": "transparent_direct",
    "uups-direct": "uups_direct",
    "uups-role": "uups_role",
    "uups-wrapper-hop": "uups_wrapper",
    "beacon-owner": "beacon_owner",
    "beacon-stop": "beacon_stop",
}
BROAD = {"VERIFIED_STRICT", "VERIFIED", "VERIFIED_STRUCT"}


def n50(group_weights):
    positive = np.sort(group_weights[group_weights > 0].to_numpy(dtype=float))[::-1]
    if not len(positive):
        raise ValueError("No positive weight in a comparison group")
    return int(np.searchsorted(np.cumsum(positive) / positive.sum(), 0.5) + 1)


def outcomes(rows):
    c = int(rows["authority_confirmed"].sum())
    r = int(rows["any_refuted"].sum())
    return {"drawn": len(rows), "confirmed": c, "refuted": r, "undetermined": len(rows) - c - r}


def reaggregate(e9, files):
    if e9["proxy_address"].isna().any() or e9["proxy_address"].duplicated().any():
        raise ValueError("Missing or duplicate population identifiers")
    weights = e9["mce_lower_bound"]
    if not np.isfinite(weights).all() or (weights < 0).any() or weights.sum() <= 0:
        raise ValueError("Invalid population weights")
    total_weight = weights.sum()
    path_rows = []
    audit = []
    for pattern, label in STRATA.items():
        frame = e9.loc[e9["pattern"].eq(pattern)]
        cases = files[pattern].copy()
        for col in CASE_COLUMNS[1:]:
            normalized = cases[col].astype(str).str.strip().str.lower().map({"false": False, "true": True})
            if normalized.isna().any():
                raise ValueError(f"Invalid outcome flag in {label}")
            cases[col] = normalized
        if (cases["authority_confirmed"] & cases["any_refuted"]).any():
            raise ValueError(f"A record has contradictory outcomes in {label}")
        if cases["proxy_address"].duplicated().any() or not cases["proxy_address"].isin(frame["proxy_address"]).all():
            raise ValueError(f"Sample has duplicate or out-of-frame rows in {label}")
        cases = cases.merge(frame, on="proxy_address", validate="one_to_one")
        counts = outcomes(cases)
        no_nominee = 0
        if label == "beacon_stop":
            if counts["confirmed"] or counts["refuted"]:
                raise ValueError("Audit of Beacon-stop records differs from the reported abstentions")
            no_nominee = len(cases)
            counts["undetermined"] = 0
        else:
            audit.append(cases)
        path_rows.append({"path": label, "frame_records": len(frame),
                          "frame_weight_pct": round(100 * frame["mce_lower_bound"].sum() / total_weight, 2),
                          **counts, "no_upstream_nominee": no_nominee})
    audit = pd.concat(audit, ignore_index=True)
    evidence = audit["verdict_v2"].isin(BROAD)
    group_rows = [{"e9_group": name, **outcomes(audit.loc[mask])} for name, mask in (
        ("broad_evidence", evidence), ("outside_broad_evidence", ~evidence))]
    fallback = e9["final_address"].where(e9["verdict_v2"].ne("UNTESTABLE_WRAPPER"), e9["first_address"])
    subsets = {
        "full": e9,
        "exclude_e4_n_p_d": e9[~e9["cls"].isin(["N", "P", "D"])],
        "broad_e9_evidence": e9[e9["verdict_v2"].isin(BROAD)],
        "strict_e9_pass": e9[e9["verdict_v2"].eq("VERIFIED_STRICT")],
        "untestable_wrappers_at_first": e9.assign(final_address=fallback),
        "audit_nominated": audit,
        "audit_confirmed": audit[audit["authority_confirmed"]],
    }
    concentrations = []
    for label, group in subsets.items():
        first = group.groupby("first_address")["mce_lower_bound"].sum()
        comparison = group.groupby("final_address")["mce_lower_bound"].sum()
        audited = label.startswith("audit_")
        concentrations.append({
            "analysis": label, "records": len(group),
            "weight_share_of_full_pct": round(100 * group["mce_lower_bound"].sum() / total_weight, 3 if audited else 2),
            "first_address_count": len(first) if audited else None,
            "comparison_address_count": len(comparison) if audited else None,
            "n50_first": n50(first), "n50_comparison": n50(comparison),
        })
    return {"audit_by_path": pd.DataFrame(path_rows), "audit_by_e9": pd.DataFrame(group_rows),
            "concentration": pd.DataFrame(concentrations)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--e9", type=Path, required=True, help="E9 population parquet or CSV with the same columns")
    parser.add_argument("--audits", type=Path, required=True, help="Directory of seven completed E13 audit CSVs")
    args = parser.parse_args()
    if args.e9.suffix.lower() == ".csv":
        population = pd.read_csv(args.e9, usecols=list(COLUMNS))
    else:
        population = pd.read_parquet(args.e9, columns=list(COLUMNS))
    files = {path: pd.read_csv(args.audits / f"e13_audit_{path}.csv", usecols=list(CASE_COLUMNS)) for path in STRATA}
    tables = reaggregate(population, files)
    published = Path(__file__).resolve().parent
    for name, table in tables.items():
        expected = pd.read_csv(published / f"{name}.csv")
        pd.testing.assert_frame_equal(table, expected, check_dtype=False, check_exact=False, rtol=0, atol=1e-8)
        print(f"{name}: matches released aggregates")
    print("All three E13 tables matched the supplied case records.")


if __name__ == "__main__":
    main()
