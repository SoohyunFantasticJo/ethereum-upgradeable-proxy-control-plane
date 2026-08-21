"""Recompute manuscript checkpoints from included artifact tables.

This deliberately uses tidy CSV outputs rather than copying manuscript text.
Without ``--check`` it writes ``expected_metrics/expected_metrics.json`` and
``expected_metrics/paper_value_checks.csv``. With ``--check`` it is read-only
and exits non-zero on mismatch.
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
import math
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TAB = ROOT / "data" / "tables"
REV = ROOT / "data" / "revision_analyses"
DATA = ROOT / "data"
OUT = ROOT / "expected_metrics"


def close(a, b) -> bool:
    if isinstance(a, (float, int)) and isinstance(b, (float, int)):
        return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=5e-5)
    return a == b


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    pbs = pd.read_csv(TAB / "table_d_pbs_distribution.csv").iloc[0]
    csw = pd.read_csv(TAB / "table_i_controlrisk_sensitivity.csv").set_index("rule").loc["base"]
    pop = pd.read_csv(TAB / "table_population_flow.csv").set_index("stage")
    tl = pd.read_csv(REV / "a2_timelock_delay_bands.csv").set_index("delay_band")
    safe = pd.read_csv(REV / "a2_safe_threshold_distribution.csv")
    trans = pd.read_csv(DATA / "transitions_690.csv")
    addr = pd.read_csv(DATA / "controller_owner_address_comparison_189.csv")
    align = pd.read_csv(REV / "a4rv2_summary.csv").iloc[0]
    auth = pd.read_csv(DATA / "uups_source_diagnostic_240.csv")
    rank = pd.read_csv(REV / "a6_rank_similarity.csv").set_index("score")
    conc = pd.read_csv(DATA / "experiments/exp4v2_table_a3_concentration.csv").set_index("aggregation_unit")
    coverage = pd.read_csv(TAB / "risk_metric_data_coverage.csv").set_index("metric")
    eoa = pd.read_csv(TAB / "eoa_multidomain_summary.csv").set_index("metric")
    fig5 = pd.read_csv(TAB / "figure_upgrade_lineage_signals.csv").set_index("label")
    funcdiag = pd.read_csv(DATA / "function_domain_diagnostic_1098.csv")
    abi_audit = pd.read_csv(DATA / "validation/exp2_prompt_assisted_labels.csv")
    owner_audit = pd.read_csv(DATA / "validation/exp3_prompt_assisted_labels_final.csv")
    negative_audit = pd.read_csv(DATA / "negative_class_review_100.csv")

    # Exact transition counts among the ABI-assessable canonical classes.
    tc = trans["change_type_fixed"].value_counts()
    assessable_classes = ["NO_CHANGE", "ADDITION_ONLY", "FUNCTION_REMOVED", "SIGNATURE_CHANGED"]
    assessable = int(sum(int(tc.get(k, 0)) for k in assessable_classes))

    unresolved_layer = auth["layer"].isin(["opaque", "unresolved"])
    delegated = ((auth["mechanism"] == "UNCLEAR") &
                 auth["mechanism_detail"].fillna("").str.contains(r"_beforeUpgrade|isAdmin", regex=True))
    mechanism_identified = int((unresolved_layer &
        (auth["mechanism"].isin(["OWNER", "ROLE", "MSGSENDER_CHECK", "OTHER_MODIFIER"]) | delegated)).sum())
    unresolved_new_addresses = int((unresolved_layer & (auth["n_resolved_addrs"].fillna(0) > 0)).sum())
    only_owner = auth[(auth["layer"] == "resolved") & (auth["mechanism"] == "OWNER") & auth["address_match"].notna()]
    only_owner_match = int((only_owner["address_match"].astype(str).str.lower() == "true").sum())
    only_owner_n = int(len(only_owner))

    computed = {
        "PBS = 1 (all PBS-eligible), numerator": int(pbs.pbs_eq_1_count),
        "PBS = 1 (all PBS-eligible), denominator": int(pbs.n_proxies),
        "PBS = 1 (>=2 domains), numerator": int(pbs.pbs_eq_1_domains_ge2_count),
        "PBS = 1 (>=2 domains), denominator": int(pbs.pbs_eq_1_domains_ge2_total),
        "PBS = 1 (>=3 domains), numerator": int(pbs.pbs_eq_1_domains_ge3_count),
        "PBS = 1 (>=3 domains), denominator": int(pbs.pbs_eq_1_domains_ge3_total),
        "CSW = 1 baseline, numerator": int(csw.control_risk_eq1_n),
        "CSW = 1 baseline, denominator": int(csw.observed_n),
        "direct-activity-filtered candidates": int(pop.loc["Direct-activity-filtered candidates", "addresses"]),
        "implementation-history records": int(pop.loc["Candidates with observed implementation-change history", "addresses"]),
        "PBS-eligible records": int(pop.loc["Implementation-resolved PBS-eligible records", "addresses"]),
        "controller-pipeline records": int(pop.loc["Controller-pipeline records", "addresses"]),
        "PBS/controller intersection": int(pop.loc["PBS/controller-analysis intersection", "addresses"]),
        "observable-controller-attributed": int(pop.loc["Observable-controller-attributed records", "addresses"]),
        "type-axis-defined MCE records": int(coverage.loc["mce_complete", "observed_n"]),
        "transition NO_CHANGE": int(tc.get("NO_CHANGE", 0)),
        "transition ADDITION_ONLY": int(tc.get("ADDITION_ONLY", 0)),
        "transition FUNCTION_REMOVED": int(tc.get("FUNCTION_REMOVED", 0)),
        "transition SIGNATURE_CHANGED": int(tc.get("SIGNATURE_CHANGED", 0)),
        "ABI-assessable transitions": assessable,
        "representative proxy records": int(len(addr)),
        "decidable address comparisons": int(addr["address_verdict"].isin(["SAME_ADDRESS", "DIFFERENT_ADDRESS"]).sum()),
        "same address": int((addr["address_verdict"] == "SAME_ADDRESS").sum()),
        "beacon events excluded": int(align.beacon_events_before - align.beacon_events_after),
        "beacon events before": int(align.beacon_events_before),
        "all-proxy compatibility before count": int(align.all_proxy_compat_count_before),
        "all-proxy compatibility after count": int(align.all_proxy_compat_count_after),
        "all-proxy compatibility denominator": int(align.all_proxy_compat_n),
        "all-proxy compatibility before pct": round(100*align.all_proxy_compat_count_before/align.all_proxy_compat_n, 2),
        "all-proxy compatibility after pct": round(100*align.all_proxy_compat_count_after/align.all_proxy_compat_n, 2),
        "MCE rank Spearman after alignment": float(align.mce_rank_spearman),
        "onlyOwner agreement numerator": only_owner_match,
        "onlyOwner agreement denominator": only_owner_n,
        "unresolved mechanisms/hooks identified": mechanism_identified,
        "new addresses resolved in unresolved sample": unresolved_new_addresses,
        "Safe threshold = 1": int(safe.loc[safe.threshold == 1, "n"].sum()),
        "Safe threshold >= 2": int(safe.loc[safe.threshold >= 2, "n"].sum()),
        "Timelock d = 0": int(tl.loc["d = 0", "n"]),
        "Timelock 0 < d < 24": int(tl.loc["0 < d < 24 h", "n"]),
        "Timelock d = 24": int(tl.loc["d = 24 h", "n"]),
        "Timelock 24 < d < 72": int(tl.loc["24 < d < 72 h", "n"]),
        "Timelock d = 72": int(tl.loc["d = 72 h", "n"]),
        "Timelock 72 < d < 168": int(tl.loc["72 < d < 168 h", "n"]),
        "Timelock d >= 168": int(tl.loc["d >= 168 h", "n"]),
        "function-domain records": int(len(funcdiag)),
        "function-domain unique implementations": int(funcdiag["impl"].nunique()),
        "ABI prompt-audit records": int(len(abi_audit)),
        "ABI prompt-audit binary agreement": int(abi_audit["binary_agree"].fillna(False).astype(bool).sum()),
        "ABI prompt-audit collapsed multiclass agreement": int(abi_audit["multiclass_agree"].fillna(False).astype(bool).sum()),
        "owner-positive prompt-audit records": int(len(owner_audit)),
        "owner-positive confirmed-owner judgments": int((owner_audit["gating_class"] == "CONFIRMED_OWNER_GATED").sum()),
        "pipeline-negative prompt-audit records": int(len(negative_audit)),
        "pipeline-negative owner-gated judgments": int((negative_audit["review_class"] == "OWNER_GATED").sum()),
        "pipeline-negative role-gated judgments": int((negative_audit["review_class"] == "ROLE_GATED").sum()),
        "prompt-audit integrity-OK judgments": int((abi_audit["integrity_status"] == "OK").sum() + (owner_audit["integrity_status"] == "OK").sum() + (negative_audit["integrity_status"] == "OK").sum()),
        "EOA multi-domain denominator": int(eoa.loc["n_detectable_domains >= 2", "n"]),
        "EOA heuristic full-match numerator": int(eoa.loc["owner_matches_controller=True", "n"]),
        "lineage compatibility numerator": int(fig5.loc["All lineages: compatibility change", "count"]),
        "lineage compatibility denominator": int(fig5.loc["All lineages: compatibility change", "denominator"]),
        "first-hop entities": int(conc.loc["First-hop authority address", "n_entities"]),
        "first-hop candidate-MCE Gini": float(conc.loc["First-hop authority address", "gini"]),
        "first-hop candidate-MCE N50": int(conc.loc["First-hop authority address", "n50"]),
        "terminal entities": int(conc.loc["Terminal resolved controller", "n_entities"]),
        "terminal candidate-MCE Gini": float(conc.loc["Terminal resolved controller", "gini"]),
        "terminal candidate-MCE N50": int(conc.loc["Terminal resolved controller", "n50"]),
        "activity-MCE Spearman": float(rank.loc["MCE (base, max)", "spearman_vs_exp"]),
        "activity-MCE Top100 overlap": int(rank.loc["MCE (base, max)", "top100_overlap"]),
        "drop-single-domain-PBS Spearman": float(rank.loc["MCE drop single-domain PBS", "spearman_vs_exp"]),
        "drop-single-domain-PBS Top100 overlap": int(rank.loc["MCE drop single-domain PBS", "top100_overlap"]),
    }

    # Values as reported in manuscript v11.
    paper = {
        "PBS = 1 (all PBS-eligible), numerator": 27712,
        "PBS = 1 (all PBS-eligible), denominator": 39699,
        "PBS = 1 (>=2 domains), numerator": 12396,
        "PBS = 1 (>=2 domains), denominator": 24383,
        "PBS = 1 (>=3 domains), numerator": 8684,
        "PBS = 1 (>=3 domains), denominator": 16654,
        "CSW = 1 baseline, numerator": 34274,
        "CSW = 1 baseline, denominator": 39628,
        "direct-activity-filtered candidates": 46811,
        "implementation-history records": 45557,
        "PBS-eligible records": 39699,
        "controller-pipeline records": 39628,
        "PBS/controller intersection": 39626,
        "observable-controller-attributed": 30704,
        "type-axis-defined MCE records": 29677,
        "transition NO_CHANGE": 116,
        "transition ADDITION_ONLY": 109,
        "transition FUNCTION_REMOVED": 80,
        "transition SIGNATURE_CHANGED": 39,
        "ABI-assessable transitions": 344,
        "representative proxy records": 189,
        "decidable address comparisons": 180,
        "same address": 130,
        "beacon events excluded": 12971,
        "beacon events before": 29619,
        "all-proxy compatibility before count": 6385,
        "all-proxy compatibility after count": 6033,
        "all-proxy compatibility denominator": 10745,
        "all-proxy compatibility before pct": 59.42,
        "all-proxy compatibility after pct": 56.15,
        "MCE rank Spearman after alignment": 0.9986,
        "onlyOwner agreement numerator": 62,
        "onlyOwner agreement denominator": 65,
        "unresolved mechanisms/hooks identified": 70,
        "new addresses resolved in unresolved sample": 0,
        "Safe threshold = 1": 1008,
        "Safe threshold >= 2": 5489,
        "Timelock d = 0": 71,
        "Timelock 0 < d < 24": 347,
        "Timelock d = 24": 478,
        "Timelock 24 < d < 72": 243,
        "Timelock d = 72": 136,
        "Timelock 72 < d < 168": 5,
        "Timelock d >= 168": 143,
        "function-domain records": 1098,
        "function-domain unique implementations": 250,
        "ABI prompt-audit records": 100,
        "ABI prompt-audit binary agreement": 100,
        "ABI prompt-audit collapsed multiclass agreement": 87,
        "owner-positive prompt-audit records": 100,
        "owner-positive confirmed-owner judgments": 100,
        "pipeline-negative prompt-audit records": 100,
        "pipeline-negative owner-gated judgments": 11,
        "pipeline-negative role-gated judgments": 8,
        "prompt-audit integrity-OK judgments": 300,
        "EOA multi-domain denominator": 11667,
        "EOA heuristic full-match numerator": 8814,
        "lineage compatibility numerator": 3610,
        "lineage compatibility denominator": 7364,
        "first-hop entities": 14641,
        "first-hop candidate-MCE Gini": 0.5819,
        "first-hop candidate-MCE N50": 1320,
        "terminal entities": 11996,
        "terminal candidate-MCE Gini": 0.6307,
        "terminal candidate-MCE N50": 819,
        "activity-MCE Spearman": 0.9953,
        "activity-MCE Top100 overlap": 97,
        "drop-single-domain-PBS Spearman": 0.9931,
        "drop-single-domain-PBS Top100 overlap": 96,
    }

    refs = {
        **{k: "Fig. 5 / Table 11" for k in paper if k.startswith("PBS")},
        **{k: "Table 15" for k in paper if k.startswith("CSW")},
        **{k: "Table 2" for k in ["direct-activity-filtered candidates", "implementation-history records", "PBS-eligible records", "controller-pipeline records", "PBS/controller intersection", "observable-controller-attributed", "type-axis-defined MCE records"]},
        **{k: "Sect. 4.5.1 / Sect. 5.3" for k in paper if "prompt-audit" in k or k.startswith("owner-positive") or k.startswith("pipeline-negative")},
        "function-domain unique implementations": "Sect. 4.5 / Sect. 5.3",
        "function-domain records": "Table 10 / Sect. 5.3",
        "prompt-audit integrity-OK judgments": "Sect. 4.5.1",
    }
    metrics = {}
    for k, pv in paper.items():
        cv = computed[k]
        metrics[k] = {"paper": pv, "computed": cv, "paper_ref": refs.get(k, "manuscript v11"), "match": close(pv, cv)}

    OUT.mkdir(exist_ok=True)
    payload = {"generated_utc": datetime.now(timezone.utc).isoformat(), "random_seed": 42, "metrics": metrics}
    if not args.check:
        (OUT / "expected_metrics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
        with (OUT / "paper_value_checks.csv").open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f); w.writerow(["paper_ref", "metric", "paper_value", "computed_value", "match"])
            for k,v in metrics.items(): w.writerow([v["paper_ref"], k, v["paper"], v["computed"], v["match"]])
    mismatches = [k for k,v in metrics.items() if not v["match"]]
    print(f"metrics checked: {len(metrics)}")
    print(f"  match     : {len(metrics)-len(mismatches)}")
    print(f"  mismatch  : {len(mismatches)}")
    if mismatches:
        for k in mismatches: print(f"  {k}: paper={paper[k]} computed={computed[k]}")
    return 1 if args.check and mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
