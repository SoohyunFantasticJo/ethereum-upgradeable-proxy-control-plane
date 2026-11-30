"""Verify the ABI opportunity sensitivity from v11.0 or the bundled anonymous counts."""
import argparse
import csv
import io
from pathlib import Path
import zipfile

import pandas as pd


def project(histories, scores):
    for frame in (histories, scores):
        frame["proxy_address"] = frame["proxy_address"].str.lower()
    histories = histories.drop_duplicates("proxy_address")
    joined = histories.merge(scores, on="proxy_address", how="inner", sort=False, validate="one_to_one")
    direct = joined[joined["via_beacon"].isna()]
    beacons = joined[joined["via_beacon"].notna()].drop_duplicates("via_beacon")
    unique = pd.concat([direct, beacons], ignore_index=True)
    scored = unique.loc[unique["n_transitions"].gt(0)].copy()
    scored["event_tier"] = pd.cut(scored["upgrade_count"], [1, 3, 9, float("inf")],
                                 labels=["events_2_3", "events_4_9", "events_10plus"])
    if scored[["event_tier", "interface_break"]].isna().any().any():
        raise ValueError("Legacy-scored history lacks its event tier or stored outcome")
    scored["source_type"] = scored["via_beacon"].notna().map({True: "beacon", False: "direct"})
    scored["all_function_flag"] = scored["interface_break"].astype(int)
    columns = ["event_tier", "source_type", "n_impls", "n_unverified_impls", "all_function_flag"]
    return scored.groupby(columns, observed=True).size().reset_index(name="histories")


def summarize(counts):
    n_verified = counts["n_impls"] - counts["n_unverified_impls"]
    if n_verified.lt(1).any() or counts.loc[n_verified.eq(1), "all_function_flag"].ne(0).any():
        raise ValueError("Legacy scores violate the expected observation rule")
    rows = []
    for group in ("all", "events_2_3", "events_4_9", "events_10plus"):
        g = counts if group == "all" else counts[counts["event_tier"].eq(group)]
        remaining = g["n_impls"].sub(g["n_unverified_impls"]).ge(2)
        unpaired = g.loc[~remaining]
        denom = int(g.loc[remaining, "histories"].sum())
        total = int(g["histories"].sum())
        flags = int(g["all_function_flag"].dot(g["histories"]))
        rows.append({
            "population": group,
            "legacy_scored_histories": total,
            "exactly_one_verified_step": int(unpaired["histories"].sum()),
            "one_step_direct": int(unpaired.loc[unpaired["source_type"].eq("direct"), "histories"].sum()),
            "one_step_beacon": int(unpaired.loc[unpaired["source_type"].eq("beacon"), "histories"].sum()),
            "at_least_two_verified_steps": denom,
            "all_function_flagged": flags,
            "pct_flagged_legacy": round(100 * flags / total, 3),
            "pct_flagged_excluding_one_step": round(100 * flags / denom, 3),
        })
    return rows


def publish(rows, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--archive", type=Path, help="Public replication_artifact_v11_github.zip")
    inputs.add_argument("--from-projection", type=Path, help="Bundled anonymous history_coverage_input.csv")
    parser.add_argument("--write-projection", type=Path, help="Optional count projection to write")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.archive:
        with zipfile.ZipFile(args.archive) as archive:
            def read_table(name, columns):
                return pd.read_parquet(io.BytesIO(archive.read(f"data/processed/{name}.parquet")), columns=columns)
            histories = read_table("upgrades_population", ["proxy_address", "via_beacon", "upgrade_count"])
            scores = read_table("mis_components", ["proxy_address", "n_impls", "n_transitions",
                                                   "n_unverified_impls", "interface_break"])
            counts = project(histories, scores)
    else:
        counts = pd.read_csv(args.from_projection)
    if args.write_projection:
        args.write_projection.parent.mkdir(parents=True, exist_ok=True)
        counts.to_csv(args.write_projection, index=False)
    publish(summarize(counts), args.output)
