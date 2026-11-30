"""Recompute scores in direct-event histories fully covered by the 100 frozen ABI pairs."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from recompute_frozen_pairs import function_sets


def read_verified_sets(archive):
    index = csv.DictReader(io.StringIO(archive.read("manifests/exp2_evidence_index.csv").decode()))
    known = {}
    for rec in index:
        for side in ("old", "new"):
            name = f"frozen_evidence/abi_pairs_100/{rec['transition_id']}/{side}_abi.json"
            raw = archive.read(name)
            if hashlib.sha256(raw).hexdigest() != rec[side + "_abi_sha256"]:
                raise ValueError("Stored ABI and evidence digest differ")
            key = rec["impl_" + side].lower()
            values = function_sets(json.loads(raw))
            if key in known and known[key] != values:
                raise ValueError("Conflicting function sets for the same implementation")
            known[key] = values
    return known


def analyze(archive, read_table):
    known = read_verified_sets(archive)
    pop = read_table("data/processed/upgrades_population", ["proxy_address", "via_beacon"])
    mis = read_table("data/processed/mis_components",
                     ["proxy_address", "n_impls", "n_unverified_impls", "interface_break"])
    steps = read_table("data/processed/upgrade_events_population_long", ["proxy_address", "seq", "new_impl"])
    baseline = read_table("data/revision_analyses/a4rv2_proxy_level", ["proxy_address", "controller_address",
                          "ufp_new", "unverified_new_impl", "ib_new", "mis_after", "csw_after",
                          "mce_after", "exposure_base"])
    axes = read_table("data/processed/risk_metrics", ["proxy_address", "cci_a", "glr", "pbs"])
    for frame in (pop, mis, steps, baseline, axes):
        frame["proxy_address"] = frame["proxy_address"].str.lower()
    direct = pop.loc[pop["via_beacon"].isna()].drop_duplicates("proxy_address")
    steps = steps.sort_values(["proxy_address", "seq"]).dropna(subset=["new_impl"]).copy()
    steps["new_impl"] = steps["new_impl"].str.lower()
    steps = steps.loc[steps["new_impl"].str.len().eq(42)]
    same_step = steps["proxy_address"].eq(steps["proxy_address"].shift()) & steps["new_impl"].eq(steps["new_impl"].shift())
    seq = steps.loc[~same_step].groupby("proxy_address")["new_impl"].agg(tuple).rename("impl_sequence")
    h = direct.merge(mis, on="proxy_address", validate="one_to_one").merge(seq, on="proxy_address",
                                                                           validate="one_to_one")
    full = h["impl_sequence"].map(len).eq(h["n_impls"]) & h["n_impls"].ge(2)
    h = h.loc[full].copy()
    all_available = h["impl_sequence"].map(lambda q: all(x in known and bool(known[x][0]) for x in q))
    h = h.loc[all_available].copy()
    # Restrict to rows that can be assigned the original aligned record-level score.
    w = h.merge(baseline, on="proxy_address", validate="one_to_one").merge(axes, on="proxy_address",
                                                                          validate="one_to_one")
    if len(w) == 0 or w["n_unverified_impls"].ne(0).any():
        raise ValueError("Complete coverage disagrees with the frozen MIS input")
    transition_counts = []
    for key, source_set in (("all", 0), ("nonview", 1)):
        def count_flags(seq):
            return sum(bool(known[old][source_set] - known[new][0]) for old, new in zip(seq, seq[1:]))
        counts = w["impl_sequence"].map(count_flags)
        w["ib_" + key] = counts.gt(0).astype(int)
        transition_counts.append(int(counts.sum()))
        w["mis_" + key] = w[["ufp_new", "ib_" + key, "unverified_new_impl"]].max(axis=1)
        w["csw_" + key] = w[["cci_a", "glr", "pbs", "mis_" + key]].max(axis=1)
        w["mce_" + key] = w["exposure_base"] * w["csw_" + key]
    if w["ib_all"].ne(w["interface_break"]).any() or w["ib_all"].ne(w["ib_new"]).any():
        raise ValueError("All-function flags differ from baseline")
    max_residuals = {}
    for field in ("mis", "csw", "mce"):
        if not np.allclose(w[field + "_all"], w[field + "_after"], rtol=0, atol=1e-9, equal_nan=True):
            raise ValueError("All-function scores differ from the published baseline")
        max_residuals[field] = float((w[field + "_all"] - w[field + "_after"]).abs().max())
    attributed = w["controller_address"].notna()
    grouped = w.loc[attributed].groupby("controller_address")[["mce_all", "mce_nonview"]].sum()
    ranks = grouped.rank(ascending=False, method="average")
    def changed(field):
        return (w[field + "_all"] - w[field + "_nonview"]).abs().gt(1e-9)
    return {
        "frozen_implementation_abis": len(known),
        "qualifying_direct_histories_before_score_join": len(h),
        "covered_scored_direct_proxy_records": len(w),
        "distinct_ordered_implementation_sequences": int(w["impl_sequence"].nunique()),
        "distinct_implementation_addresses_in_scored_histories": len({x for q in w["impl_sequence"] for x in q}),
        "adjacent_pair_occurrences": int(w["impl_sequence"].map(len).sub(1).sum()),
        "all_function_flagged_pair_occurrences": transition_counts[0],
        "nonview_flagged_pair_occurrences": transition_counts[1],
        "all_function_flagged_records": int(w["ib_all"].sum()),
        "nonview_flagged_records": int(w["ib_nonview"].sum()),
        "all_function_max_absolute_residual_against_stored_scores": max_residuals,
        "proxy_records_with_changed_MIS": int(changed("mis").sum()),
        "proxy_records_with_changed_CSW": int(changed("csw").sum()),
        "proxy_records_with_changed_MCE": int(changed("mce").sum()),
        "attributed_proxy_records": int(attributed.sum()),
        "attributed_proxy_records_with_changed_MIS": int((attributed & changed("mis")).sum()),
        "attributed_proxy_records_with_changed_CSW": int((attributed & changed("csw")).sum()),
        "attributed_proxy_records_with_changed_MCE": int((attributed & changed("mce")).sum()),
        "distinct_controller_addresses": len(grouped),
        "controller_totals_changed": int((grouped["mce_all"] - grouped["mce_nonview"]).abs().gt(1e-9).sum()),
        "controller_midranks_changed": int(ranks["mce_all"].ne(ranks["mce_nonview"]).sum()),
        "controller_spearman": round(float(spearmanr(grouped["mce_all"], grouped["mce_nonview"]).statistic), 6),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v11_zip", type=Path)
    parser.add_argument("output_json", type=Path)
    args = parser.parse_args()
    with zipfile.ZipFile(args.v11_zip) as archive:
        def read_table(stem, columns):
            return pd.read_parquet(io.BytesIO(archive.read(stem + ".parquet")), columns=columns)
        result = analyze(archive, read_table)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
