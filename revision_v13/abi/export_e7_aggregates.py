"""Export non-identifying counts and ranking checks from the authors' frozen E7 files."""
import argparse
import json
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr

HISTORY_COLUMNS = ["proxy_address", "via_beacon", "ib_all", "ib_nonview",
                   "n_transitions", "n_transitions_both_available",
                   "n_flag_tr_all", "n_flag_tr_nonview"]
SCORE_COLUMNS = ["controller_address", "mis_all", "mis_nonview", "csw_all", "csw_nonview",
                 "mce_all", "mce_nonview"]


def history_results(h):
    if h["proxy_address"].duplicated().any():
        raise ValueError("Frozen E7 history file contains duplicate proxy keys")
    unique = pd.concat([h[h["via_beacon"].isna()],
                        h.dropna(subset=["via_beacon"]).drop_duplicates("via_beacon")])
    scored = unique.loc[unique["ib_all"].notna()]
    if (scored["ib_nonview"].isna().any() or
            scored["ib_nonview"].gt(scored["ib_all"]).any() or
            scored["n_flag_tr_nonview"].gt(scored["n_flag_tr_all"]).any() or
            scored["n_flag_tr_all"].gt(scored["n_transitions_both_available"]).any() or
            not scored["n_transitions"].gt(0).all()):
        raise ValueError("Inconsistent E7 availability or flags")
    paired = scored.loc[scored["n_transitions_both_available"].gt(0)]
    unpaired = scored.loc[scored["n_transitions_both_available"].eq(0)]
    if len(unpaired) + len(paired) != len(scored) or unpaired[["ib_nonview", "ib_all"]].ne(0).any().any():
        raise ValueError("Inconsistent coverage of flags by paired ABI comparisons")
    return {
        "legacy_scored_histories": len(scored),
        "without_two_available_function_sets": len(unpaired),
        "histories_with_at_least_one_available_comparison": len(paired),
        "histories_flagged_all": int(paired["ib_all"].sum()),
        "histories_flagged_nonview": int(paired["ib_nonview"].sum()),
        "available_implementation_comparisons": int(paired["n_transitions_both_available"].sum()),
        "comparisons_flagged_all": int(paired["n_flag_tr_all"].sum()),
        "comparisons_flagged_nonview": int(paired["n_flag_tr_nonview"].sum()),
    }


def score_results(s):
    grouped_weights = s.dropna(subset=["controller_address"]).groupby("controller_address")[
        ["mce_all", "mce_nonview"]].sum()
    old_top = grouped_weights["mce_all"].nlargest(100)
    new_top = grouped_weights["mce_nonview"].nlargest(100)
    common_ranks = grouped_weights.rank(ascending=False, method="average")
    return {
        "scored_proxy_input_rows": len(s),
        "MIS_changed_rows_at_tolerance_1e-9": int((s["mis_all"] - s["mis_nonview"]).abs().gt(1e-9).sum()),
        "CSW_changed_rows_at_tolerance_1e-9": int((s["csw_all"] - s["csw_nonview"]).abs().gt(1e-9).sum()),
        "MIS_missing_in_exactly_one_rule": int((s["mis_all"].isna() != s["mis_nonview"].isna()).sum()),
        "CSW_missing_in_exactly_one_rule": int((s["csw_all"].isna() != s["csw_nonview"].isna()).sum()),
        "controller_address_totals_ranked": len(grouped_weights),
        "controller_spearman": float(spearmanr(grouped_weights["mce_all"], grouped_weights["mce_nonview"]).statistic),
        "controller_top100_membership_overlap": len(old_top.index.intersection(new_top.index)),
        "controller_max_absolute_midranks_change": float((common_ranks["mce_all"]-common_ranks["mce_nonview"]).abs().max()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("e7_directory", type=Path, help="Author's frozen outputs/revision_v12/e7 directory")
    parser.add_argument("output_json", type=Path)
    args = parser.parse_args()
    history_file = args.e7_directory / "e7_history_level.parquet"
    score_file = args.e7_directory / "e7_proxy_level.parquet"
    summary_file = args.e7_directory / "e7_summary.json"
    if not any(p.is_file() for p in (history_file, score_file, summary_file)):
        raise SystemExit("Provide the original E7 history, score or summary file.")
    result = {}
    if summary_file.is_file():
        summary = json.loads(summary_file.read_text())
        unique = next(t for t in summary["table"] if t["weighting"].startswith("unique_weighted"))
        result["frozen_E7_summary_counts"] = {
            "legacy_scored_histories": unique["histories_assessable"],
            "histories_flagged_all": unique["hist_flag_all"],
            "histories_flagged_nonview": unique["hist_flag_nonview"],
            "available_implementation_comparisons": unique["transitions_both_available"],
            "comparisons_flagged_all": unique["tr_flag_all"],
            "comparisons_flagged_nonview": unique["tr_flag_nonview"],
        }
        fields = ["mis_changed", "csw_changed", "proxy_mce_spearman",
                  "ctrl_mce_spearman", "ctrl_top100_overlap"]
        result["frozen_E7_score_summary"] = {key: summary["downstream"][key] for key in fields}
    if history_file.is_file():
        result["history_and_comparison_counts"] = history_results(pd.read_parquet(history_file, columns=HISTORY_COLUMNS))
    if score_file.is_file():
        result["score_and_ranking"] = score_results(pd.read_parquet(score_file, columns=SCORE_COLUMNS))
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
