"""Offline regression checks of the public aggregate generator, using invented records."""
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from summarize_saved_validation import InputError, summarize


def expect_input_error(f):
    try:
        f()
    except InputError:
        return
    raise AssertionError("Expected input validation to fail.")


with TemporaryDirectory() as directory:
    base = Path(directory)
    e9 = base / "cohort.csv"
    e3c = base / "trace.csv"
    outcomes = ["confirmed (Upgraded emitted)", "success without Upgraded (fallback/no-op)",
                "reverted after Upgraded", "reverted", "no candidate/impl", "no steps",
                "no wrapper step", "beacon impl unresolved", "wrapper path unresolved",
                "error: confidential-detail-should-not-print"]
    trace = pd.DataFrame({
        "proxy_address": [f"example-private-{i}" for i in range(len(outcomes))],
        "pattern": "uups-direct", "verdict": "PASS", "result": outcomes,
    })
    trace.to_csv(e3c, index=False)
    cohort = trace[["proxy_address", "pattern"]].copy()
    cohort["verdict_v2"] = "VERIFIED_STRICT"
    for suffix, verdict in [
        ("other", "INDETERMINATE"), ("candidate", "UNPROTECTED_CANDIDATE"),
        ("open", "FLAG_OPEN"), ("unobserved", "VERIFIED"),
    ]:
        cohort.loc[len(cohort)] = [f"example-private-{suffix}", "uups-direct", verdict]
    cohort.to_csv(e9, index=False)
    r = summarize(e3c, e9, 400)
    rows = {(x["pattern"], x["verdict"]):x for x in r["trace_by_stratum"]}
    passed = rows[("uups-direct", "PASS")]
    omitted = rows[("uups-direct", "DIFF")]
    empty = rows[("beacon-owner", "PASS")]
    assert (passed["selected_observed"], passed["testable"], passed["confirmed"],
            passed["nonconfirmed_testable"], passed["untestable"]) == (10, 4, 1, 3, 6)
    assert passed["confirmed_among_testable_pct"] == 25
    assert len(passed["untestable_by_reason"]) == 6 and max(passed["untestable_by_reason"].values()) == 1
    assert omitted["scheduled_rows_missing"] == 1 and omitted["confirmed_among_testable_pct"] is None
    assert empty["scheduled_draw"] == empty["testable"] == 0
    assert r["coverage"] == "incomplete_trace_file"
    assert r["scheduled_rows_missing"] == 1 and r["outside_trace_sampling_frame"] == 3
    assert next(x for x in r["cohort_by_path"] if x["pattern"] == "uups-direct")["other_or_withheld"] == 3
    assert "example-private" not in str(r) and "confidential-detail" not in str(r)
    assert "UNPROTECTED" not in str(r)
    assert summarize(e3c, None, 400)["coverage"] == "sampling_frame_not_supplied"
    c = summarize(None, e9, 400)
    assert "selected_observed" not in c["trace_by_stratum"][0] and c["trace_status"] == "not_supplied"
    expect_input_error(lambda: summarize(e3c, base / "missing.parquet", 400))
    expect_input_error(lambda: summarize(e3c, e9, 2))
    trace.loc[len(trace)] = ["example-private-unobserved", "uups-direct", "DIFF", "reverted"]
    trace.to_csv(e3c, index=False)
    assert summarize(e3c, e9, 400)["coverage"] == "observed_counts_complete"
    trace.loc[0, "verdict"] = "DIFF"
    trace.to_csv(e3c, index=False)
    expect_input_error(lambda: summarize(e3c, e9, 400))
    trace.loc[0,"verdict"] = "PASS"
    trace.loc[0,"result"] = "unknown-sensitive"
    trace.to_csv(e3c,index=False)
    expect_input_error(lambda: summarize(e3c, e9, 400))
    trace.loc[0,"proxy_address"] = trace.loc[1,"proxy_address"]
    trace.to_csv(e3c,index=False)
    expect_input_error(lambda: summarize(e3c, e9, 400))
print("All synthetic checks passed.")
