"""Recompute selector loss, history scores and ranks with the standard library."""
import argparse
import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import correlation

HERE = Path(__file__).resolve().parent
TOL = 1e-9


def rank(values):
    order = sorted(values, key=values.__getitem__, reverse=True)
    result = {}
    start = 0
    while start < len(order):
        stop = start + 1
        while stop < len(order) and values[order[stop]] == values[order[start]]:
            stop += 1
        midpoint = ((start + 1) + stop) / 2
        for key in order[start:stop]:
            result[key] = midpoint
        start = stop
    return result


def max_observed(*values):
    return max(v for v in values if v is not None)


def analyze(data):
    if data["schema"] != 1:
        raise ValueError("Unknown input schema")
    interfaces = [(set(row["all"]), set(row["nonview"])) for row in data["interfaces"]]
    if any(not nv.issubset(whole) for whole, nv in interfaces):
        raise ValueError("Non-view set exceeds full interface")
    def pair_flags(old_id, new_id):
        old, prev_nonview = interfaces[old_id]
        new, curr_nonview = interfaces[new_id]
        return bool(old - new), bool(prev_nonview - new), bool((prev_nonview & new) - curr_nonview)

    pairs = data["selected_pairs"]
    pairs_count = dict(frozen_pairs=len(pairs), available_pairs=0, all_function_flags=0, nonview_flags=0,
                       readonly_only_flags=0, unflagged_pairs=0, mutability_demotion_without_selector_loss=0)
    represented, any_all, any_nonview = set(), set(), set()
    for pair in pairs:
        old, new = pair["old"], pair["new"]
        if interfaces[old][0] and interfaces[new][0]:
            key = pair["record"]
            represented.add(key)
            a, nv, demoted = pair_flags(old, new)
            pairs_count["available_pairs"] += 1
            pairs_count["all_function_flags"] += int(a)
            pairs_count["nonview_flags"] += int(nv)
            pairs_count["readonly_only_flags"] += int(a and not nv)
            pairs_count["unflagged_pairs"] += int(not a)
            pairs_count["mutability_demotion_without_selector_loss"] += int(demoted and not a)
            if a:
                any_all.add(key)
            if nv:
                any_nonview.add(key)
    pairs_count.update(represented_proxy_keys_among_available_pairs=len(represented),
                       represented_proxy_keys_with_flagged_selected_pair_all=len(any_all),
                       represented_proxy_keys_with_flagged_selected_pair_nonview=len(any_nonview))

    histories = data["covered_direct_records"]
    scored = [r for r in histories if "score" in r]
    sequences = [tuple(r["implementations"]) for r in scored]
    max_residual = {"mis": 0., "csw": 0., "mce": 0.}
    counters = {
        "frozen_implementation_abis":len(interfaces),
        "qualifying_direct_histories_before_score_join":len(histories),
        "covered_scored_direct_proxy_records":len(scored),
        "distinct_ordered_implementation_sequences":len(set(sequences)),
        "distinct_implementation_addresses_in_scored_histories":len({s for seq in sequences for s in seq}),
        "adjacent_pair_occurrences":sum(len(s)-1 for s in sequences),
        "all_function_flagged_pair_occurrences":0, "nonview_flagged_pair_occurrences":0,
        "all_function_flagged_records":0, "nonview_flagged_records":0,
        "all_function_max_absolute_residual_against_stored_scores":max_residual,
        "attributed_proxy_records":0,
    }
    for name in ("MIS", "CSW", "MCE"):
        counters["proxy_records_with_changed_" + name] = 0
        counters["attributed_proxy_records_with_changed_" + name] = 0
    by_group = [defaultdict(list), defaultdict(list)]
    for r, seq in zip(scored, sequences):
        if len(seq) < 2 or any(not interfaces[i][0] for i in seq):
            raise ValueError("Uncovered record in the complete-history cohort")
        pairsets = [pair_flags(old, new) for old, new in zip(seq, seq[1:])]
        totals = [sum(flags[i] for flags in pairsets) for i in (0,1)]
        flags = [int(n > 0) for n in totals]
        s = r["score"]
        if flags[0] != r["legacy_all_function_flag"] or flags[0] != s["ib_new"]:
            raise ValueError("All-function flags differ from stored data")
        for i, key in enumerate(("all_function", "nonview")):
            counters[key + "_flagged_pair_occurrences"] += totals[i]
            counters[key + "_flagged_records"] += flags[i]
        scores = []
        for f in flags:
            mis = max_observed(s["ufp_new"], f, s["unverified_new_impl"])
            csw = max_observed(s["cci_a"], s["glr"], s["pbs"], mis)
            scores.append((mis, csw, s["exposure_base"] * csw))
        group = r["group"]
        counters["attributed_proxy_records"] += int(group is not None)
        for i, name in enumerate(("mis", "csw", "mce")):
            residual = abs(scores[0][i] - s[name + "_after"])
            if residual > TOL:
                raise ValueError(f"Stored all-function {name} differs from recomputation")
            max_residual[name] = max(max_residual[name], residual)
            if abs(scores[0][i] - scores[1][i]) > TOL:
                counters["proxy_records_with_changed_" + name.upper()] += 1
                if group is not None:
                    counters["attributed_proxy_records_with_changed_" + name.upper()] += 1
        if group is not None:
            for i in (0, 1):
                by_group[i][group].append(scores[i][2])
    sums = [{g: math.fsum(weights) for g, weights in groups.items()} for groups in by_group]
    ranks = [rank(g) for g in sums]
    ids = sorted(sums[0])
    counters.update(
        distinct_controller_addresses=len(ids),
        controller_totals_changed=sum(abs(sums[0][g] - sums[1][g]) > TOL for g in ids),
        controller_midranks_changed=sum(ranks[0][g] != ranks[1][g] for g in ids),
        controller_spearman=round(correlation([ranks[0][g] for g in ids], [ranks[1][g] for g in ids]), 6),
    )
    return {"selected_pairs": pairs_count, "covered_direct_scores": counters}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "portable_input.json.gz")
    parser.add_argument("--expected-dir", type=Path, default=HERE.parent)
    parser.add_argument("--output", type=Path, help="Optional aggregate results JSON")
    args = parser.parse_args()
    with gzip.open(args.input, "rt", encoding="utf-8") as file:
        result = analyze(json.load(file))
    with (args.expected_dir / "frozen_pairs_100.csv").open(newline="") as f:
        observed = list(csv.DictReader(f))
        if len(observed) != 1:
            raise ValueError("Expected one aggregate row for the pair panel")
        pairs = {k:int(v) for k, v in observed[0].items()}
    score = json.loads((args.expected_dir / "covered_direct_scores.json").read_text())
    if result != {"selected_pairs": pairs, "covered_direct_scores":score}:
        raise SystemExit("Mismatch against the original-archive computations.")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(f"Verified {len(pairs)} pair-panel fields and {len(score)} complete-history fields.")


if __name__ == "__main__":
    main()
