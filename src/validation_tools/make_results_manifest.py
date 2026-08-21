"""Build a machine-readable manifest of manuscript results directly from frozen output tables."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


def resolve_root(arg):
    if arg:
        return Path(arg)
    return Path(__file__).resolve().parent.parent.parent


def entry(value, source_file, calculation, unit, denominator_definition):
    return {
        "value": value,
        "source_file": source_file,
        "calculation": calculation,
        "unit": unit,
        "denominator_definition": denominator_definition,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package-root", default=None)
    args = ap.parse_args()
    root = resolve_root(args.package_root)

    EXP = root / "experiments"
    VAL = root / "validation"
    REP = root / "reproducibility"
    REP.mkdir(parents=True, exist_ok=True)

    required = [
        EXP / "exp2_revised_table_t2.csv",
        VAL / "exp2_prompt_assisted_comparison_summary.csv",
        EXP / "exp3_independent_address_recheck_189.csv",
        EXP / "exp6v4_missing_creation_summary.csv",
        EXP / "exp1_uups_address_agreement_corrected.csv",
        EXP / "exp5v2_table_m1_rank_similarity.csv",
    ]
    missing = [p for p in required if not p.exists()]
    if missing:
        print("[]   :", file=sys.stderr)
        for p in missing:
            print(f"  {p}", file=sys.stderr)
        sys.exit(2)

    # ── exp2 ────────────────────────────────────────
    t2 = pd.read_csv(EXP / "exp2_revised_table_t2.csv")
    def t2v(measure):
        s = t2[t2["measure"] == measure]
        return int(s.iloc[0]["count"]) if len(s) else None

    v2 = pd.read_csv(VAL / "exp2_prompt_assisted_comparison_summary.csv")
    bb = v2[v2["pipeline_class"] == "BINARY_BREAK_OVERALL"].iloc[0]
    mc = v2[v2["pipeline_class"] == "MULTICLASS_OVERALL"].iloc[0]

    brk = t2[t2["measure"] == "any breaking change"]
    brk_rate = float(brk.iloc[0]["rate_pct"]) / 100 if len(brk) else None
    brk_ci = str(brk.iloc[0]["cluster_bootstrap_ci"]) if len(brk) else None

    exp2 = {
        "binary_validation_n": entry(
            int(bb["n"]), "validation/exp2_prompt_assisted_comparison_summary.csv",
            "BINARY_BREAK_OVERALL row, column n", "count",
            "all item-by-item audit records"),
        "binary_agreement": entry(
            int(bb["agree"]), "validation/exp2_prompt_assisted_comparison_summary.csv",
            "BINARY_BREAK_OVERALL row, column agree", "count",
            "breaking/non-breaking   pipeline  "),
        "binary_kappa": entry(
            float(bb["binary_kappa"]), "validation/exp2_prompt_assisted_comparison_summary.csv",
            "column binary_kappa", "cohen_kappa", " "),
        "multiclass_agreement": entry(
            int(mc["agree"]), "validation/exp2_prompt_assisted_comparison_summary.csv",
            "MULTICLASS_OVERALL row, column agree", "count",
            "4   . MIXED_ADD_REMOVE FUNCTION_REMOVED collapse for comparison"),
        "multiclass_kappa": entry(
            float(mc["multiclass_kappa"]), "validation/exp2_prompt_assisted_comparison_summary.csv",
            "column multiclass_kappa", "cohen_kappa", " "),
        "pipeline_no_change": entry(
            t2v("NO_CHANGE"), "experiments/exp2_revised_table_t2.csv",
            "measure=NO_CHANGE, column count", "count",
            "transitions assessable after parser correction"),
        "pipeline_addition_only": entry(
            t2v("ADDITION_ONLY"), "experiments/exp2_revised_table_t2.csv",
            "measure=ADDITION_ONLY, column count", "count", ""),
        "pipeline_function_removed": entry(
            t2v("FUNCTION_REMOVED"), "experiments/exp2_revised_table_t2.csv",
            "measure=FUNCTION_REMOVED, column count", "count", ""),
        "pipeline_signature_changed": entry(
            t2v("SIGNATURE_CHANGED"), "experiments/exp2_revised_table_t2.csv",
            "measure=SIGNATURE_CHANGED, column count", "count", ""),
        "transition_break_rate": entry(
            brk_rate, "experiments/exp2_revised_table_t2.csv",
            "measure='any breaking change', rate_pct/100", "proportion",
            "ABI  assessable transitions (344)"),
        "transition_break_ci": entry(
            brk_ci, "experiments/exp2_revised_table_t2.csv",
            "lineage-cluster bootstrap 95% CI", "interval",
            ""),
    }

    # ── exp3 ────────────────────────────────────────
    r = pd.read_csv(EXP / "exp3_independent_address_recheck_189.csv")
    vc = r["address_verdict"].value_counts()
    same = int(vc.get("SAME_ADDRESS", 0))
    diff = int(vc.get("DIFFERENT_ADDRESS", 0))
    dec = same + diff
    blocks = r["snapshot_block"].dropna().unique()

    e1 = pd.read_csv(EXP / "exp1_uups_address_agreement_corrected.csv")
    prim = e1[e1["subset"].str.contains("onlyOwner", case=False, na=False)]
    prim = prim.iloc[0] if len(prim) else None

    src = "experiments/exp3_independent_address_recheck_189.csv"
    exp3 = {
        "address_same": entry(same, src, "address_verdict == SAME_ADDRESS", "count",
                              "decidable cases"),
        "address_different": entry(diff, src, "address_verdict == DIFFERENT_ADDRESS",
                                   "count", "decidable cases"),
        "address_decidable": entry(dec, src, "SAME_ADDRESS + DIFFERENT_ADDRESS", "count",
                                   "189  decidable "),
        "address_same_rate": entry(round(same/dec, 6) if dec else None, src,
                                   "address_same / address_decidable", "proportion",
                                   "decidable cases  "),
        "controller_unresolved": entry(
            int(vc.get("UPGRADE_CONTROLLER_UNRESOLVED", 0)), src,
            "address_verdict == UPGRADE_CONTROLLER_UNRESOLVED", "count",
            " "),
        "not_owner_authorized_uups": entry(
            int(vc.get("NOT_OWNER_AUTHORIZED_UUPS", 0)), src,
            "address_verdict == NOT_OWNER_AUTHORIZED_UUPS", "count",
            "_authorizeUpgrade onlyOwner   "),
        "address_recheck_block": entry(
            int(blocks[0]) if len(blocks) == 1 else None, src,
            "column snapshot_block", "block_number", " "),
    }
    if prim is not None:
        exp3["uups_onlyowner_agreement"] = entry(
            f"{int(prim['match'])}/{int(prim['n'])}",
            "experiments/exp1_uups_address_agreement_corrected.csv",
            "subset='source-confirmed onlyOwner'", "ratio",
            " onlyOwner  owner()     ")

    # owner-gating verification
    p3 = VAL / "exp3_prompt_assisted_comparison_summary.csv"
    if p3.exists():
        g = pd.read_csv(p3).iloc[0]
        exp3["owner_gating_validation"] = entry(
            f"{int(g['n_confirmed'])}/{int(g['n_decidable'])}",
            "validation/exp3_prompt_assisted_comparison_summary.csv",
            "n_confirmed / n_decidable", "ratio",
            "item-by-item  decidable ")

    # ── exp6 ────────────────────────────────────────
    mcs = pd.read_csv(EXP / "exp6v4_missing_creation_summary.csv").iloc[0]
    exp6 = {
        "cohort_model_n": entry(
            int(mcs["n_after_fix"]), "experiments/exp6v4_missing_creation_summary.csv",
            "column n_after_fix", "count",
            "UUPS-Opaque      records"),
        "creation_missing_excluded": entry(
            int(mcs["n_creation_missing"]),
            "experiments/exp6v4_missing_creation_summary.csv",
            "column n_creation_missing", "count",
            "     "),
        "n_before_fix": entry(
            int(mcs["n_before_fix"]), "experiments/exp6v4_missing_creation_summary.csv",
            "column n_before_fix", "count", "  "),
    }

    # ── exp5 ────────────────────────────────────────
    m1 = pd.read_csv(EXP / "exp5v2_table_m1_rank_similarity.csv")
    base = m1[m1["score"].str.contains("base", case=False, na=False)]
    exp5 = {}
    if len(base):
        b = base.iloc[0]
        exp5 = {
            "exposure_mce_spearman": entry(
                float(b["spearman_vs_exp"]),
                "experiments/exp5v2_table_m1_rank_similarity.csv",
                "score='MCE (base, max)', column spearman_vs_exp", "correlation",
                "controller aggregation "),
            "top100_overlap": entry(
                int(b["top100_overlap"]),
                "experiments/exp5v2_table_m1_rank_similarity.csv",
                "column top100_overlap", "count",
                "  100 controller MCE  100 "),
        }

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "note": "   CSV  sampled.   .",
        "exp2": exp2,
        "exp3": exp3,
        "exp5": exp5,
        "exp6": exp6,
    }

    out = REP / "final_results_manifest.json"
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f": {out}")

    print("\n===   ===")
    for grp in ("exp2", "exp3", "exp5", "exp6"):
        for k, v in manifest[grp].items():
            print(f"  {grp}.{k:32s} = {v['value']}")


if __name__ == "__main__":
    main()
