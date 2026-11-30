"""Summarize existing local E3c and E9 records. Only aggregate counts are printed."""
import argparse
import json
from pathlib import Path

import pandas as pd


PATHS = (
    "transparent-direct", "transparent-wrapper-hop", "uups-direct",
    "uups-role", "uups-wrapper-hop", "beacon-owner", "beacon-stop",
    "no-impl", "error", "unknown",
)
TRACE_LABELS = ("PASS", "DIFF")
E9_GROUPS = {
    "VERIFIED_STRICT": "strict",
    "VERIFIED": "differential_only",
    "VERIFIED_STRUCT": "structural",
    "REJECTED": "rejected_tested_path",
    "RENOUNCED": "renounced",
    "UNTESTABLE_WRAPPER": "untestable_wrapper",
    "UNTESTABLE_BEACON": "untestable_beacon",
    "INDETERMINATE": "other_or_withheld",
    "UNPROTECTED_CANDIDATE": "other_or_withheld",
    "FLAG_OPEN": "other_or_withheld",
}
TRACE_OUTCOMES = {
    "confirmed (Upgraded emitted)": "confirmed",
    "success without Upgraded (fallback/no-op)": "success_no_event",
    "reverted after Upgraded": "reverted_with_event",
    "reverted": "reverted",
    "no candidate/impl": "missing_candidate_or_impl",
    "no steps": "no_steps",
    "no wrapper step": "no_wrapper_step",
    "beacon impl unresolved": "beacon_impl_unresolved",
    "wrapper path unresolved": "wrapper_path_unresolved",
}
UNTESTABLE_REASONS = (
    "missing_candidate_or_impl", "no_steps", "no_wrapper_step",
    "beacon_impl_unresolved", "wrapper_path_unresolved", "processing_error",
)
E9_TRACE = {"VERIFIED_STRICT": "PASS", "VERIFIED": "DIFF"}


class InputError(ValueError):
    """A validation failure safe to report without identifiers."""


def read_local(path, columns):
    if not path.is_file():
        raise InputError("A supplied input file does not exist.")
    if path.suffix == ".parquet":
        data = pd.read_parquet(path, columns=columns)
    else:
        data = pd.read_csv(path, usecols=columns, dtype=str)
    if data[columns].isna().any().any():
        raise InputError("Input has a missing required field.")
    data["proxy_address"] = data["proxy_address"].astype(str).str.strip().str.lower()
    if data["proxy_address"].eq("").any() or data["proxy_address"].duplicated().any():
        raise InputError("Missing or duplicated record key.")
    if not data["pattern"].isin(PATHS).all():
        raise InputError("Unrecognized path pattern. Inspect the input locally before aggregating.")
    return data


def summarize(trace_path, cohort_path, cap):
    if cap <= 0:
        raise InputError("The sampling cap must be positive.")
    report = {
        "cap": cap,
        "cohort_status": "not_supplied",
        "trace_status": "not_supplied",
    }
    strata = set()
    eligible = None
    if cohort_path is not None:
        cohort = read_local(cohort_path, ["proxy_address", "pattern", "verdict_v2"])
        if not cohort["verdict_v2"].isin(E9_GROUPS).all():
            raise InputError("Unrecognized E9 outcome.")
        report["cohort_status"] = "read"
        public_group = cohort["verdict_v2"].map(E9_GROUPS)
        groups = pd.crosstab(cohort["pattern"], public_group).reindex(
            index=PATHS, columns=list(dict.fromkeys(E9_GROUPS.values())), fill_value=0)
        groups["records"] = groups.sum(axis=1)
        report["cohort_by_path"] = groups.rename_axis("pattern").reset_index().to_dict("records")
        eligible = cohort.loc[cohort["verdict_v2"].isin(E9_TRACE)].copy()
        eligible["verdict"] = eligible["verdict_v2"].map(E9_TRACE)
        census = eligible.groupby(["pattern", "verdict"]).size().to_dict()
        report["cohort_records"] = len(cohort)
        report["outside_trace_sampling_frame"] = len(cohort) - len(eligible)
        strata.update((pat, label) for pat in PATHS for label in TRACE_LABELS)

    traces = None
    observed = {}
    if trace_path is not None:
        traces = read_local(trace_path, ["proxy_address", "pattern", "verdict", "result"])
        if not traces["verdict"].isin(TRACE_LABELS).all():
            raise InputError("Unrecognized E3c sampling verdict.")
        traces["outcome"] = traces["result"].map(TRACE_OUTCOMES)
        traces.loc[traces["result"].str.startswith("error"), "outcome"] = "processing_error"
        if traces["outcome"].isna().any():
            raise InputError("Unrecognized E3c result. Inspect the input locally before aggregating.")
        if eligible is not None:
            checked = traces.merge(eligible[["proxy_address", "pattern", "verdict"]],
                                   on=["proxy_address", "pattern", "verdict"],
                                   validate="one_to_one", how="left", indicator=True)
            if not checked["_merge"].eq("both").all():
                raise InputError("A trace row is outside its E9 sampling stratum.")
        for key, group in traces.groupby(["pattern", "verdict"]):
            observed[key] = group["outcome"].value_counts().to_dict()
        strata.update(observed)
        report["trace_status"] = "read"
        report["trace_rows_observed"] = len(traces)

    rows = []
    for pattern, verdict in sorted(strata):
        key = (pattern, verdict)
        row = {"pattern": pattern, "verdict": verdict}
        if eligible is not None:
            row["sampling_frame"] = int(census.get(key, 0))
            row["scheduled_draw"] = min(cap, row["sampling_frame"])
        if traces is not None:
            outcomes = observed.get(key, {})
            selected = int(sum(outcomes.values()))
            maximum = row.get("scheduled_draw", cap)
            if selected > maximum:
                raise InputError("Observed trace rows exceed the stated cap or eligible count.")
            row["selected_observed"] = selected
            if eligible is not None:
                row["scheduled_rows_missing"] = row["scheduled_draw"] - selected
            untestable = sum(outcomes.get(item, 0) for item in UNTESTABLE_REASONS)
            confirmed = outcomes.get("confirmed", 0)
            testable = selected - untestable
            row.update(
                testable=testable,
                confirmed=confirmed,
                nonconfirmed_testable=testable - confirmed,
                success_no_event=outcomes.get("success_no_event", 0),
                reverted=outcomes.get("reverted", 0),
                reverted_with_event=outcomes.get("reverted_with_event", 0),
                untestable=untestable,
                untestable_by_reason={k: outcomes.get(k, 0) for k in UNTESTABLE_REASONS},
                confirmed_among_testable_pct=round(100 * confirmed / testable, 3) if testable else None,
            )
        rows.append(row)
    report["trace_by_stratum"] = rows
    if traces is not None and eligible is not None:
        total_missing = sum(r["scheduled_rows_missing"] for r in rows)
        report["scheduled_rows_missing"] = total_missing
        report["coverage"] = "observed_counts_complete" if not total_missing else "incomplete_trace_file"
    elif traces is not None:
        report["coverage"] = "sampling_frame_not_supplied"
    else:
        report["coverage"] = "trace_file_not_supplied"
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--trace", type=Path, help="Local e3c_trace_confirm.csv (or same-schema Parquet).")
    p.add_argument("--cohort", type=Path, help="Local final e9_records_v2.parquet (or same-schema CSV).")
    p.add_argument("--cap", type=int, default=400, help="Actual sampling cap for this run (default 400).")
    args = p.parse_args()
    if args.trace is None and args.cohort is None:
        p.error("Supply at least one local input.")
    try:
        report = summarize(args.trace, args.cohort, args.cap)
    except InputError as exc:
        p.error(str(exc))
    except (KeyError, ValueError, OSError, ImportError):
        p.error("Could not read the local input and required columns. Check format and dependencies.")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
