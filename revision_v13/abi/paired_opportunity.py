"""Count comparable legacy histories supported by frozen ABI evidence (no network)."""
import argparse
import csv
import io
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent


def project(archive, read_table):
    """Build disjoint count cells; read_table reads selected Parquet columns."""
    import pandas as pd
    from recompute_covered_scores import read_verified_sets

    pop = read_table("upgrades_population", ["proxy_address", "via_beacon"])
    mis = read_table("mis_components", ["proxy_address", "n_impls", "n_transitions",
                                        "n_unverified_impls", "interface_break"])
    steps = read_table("upgrade_events_population_long", ["proxy_address", "seq", "new_impl"])
    domains = read_table("privilege_domains", ["impl", "domains"])
    witnesses = {address for address, (functions, _) in read_verified_sets(archive).items() if functions}
    for row in domains.itertuples(index=False):
        assignments = json.loads(row.domains)
        if any(name and name != "__proxy_upgrade__" for names in assignments.values() for name in names):
            witnesses.add(row.impl.lower())

    for frame in (pop, mis, steps):
        frame["proxy_address"] = frame["proxy_address"].str.lower()
    joined = pop.drop_duplicates("proxy_address").merge(mis, on="proxy_address", validate="one_to_one")
    direct = joined[joined["via_beacon"].isna()]
    beacon = joined[joined["via_beacon"].notna()].drop_duplicates("via_beacon")
    frame = pd.concat([direct, beacon], ignore_index=True)
    frame = frame[frame["n_transitions"].gt(0)].copy()
    steps = steps[steps["proxy_address"].isin(frame["proxy_address"])].dropna(subset=["new_impl"]).copy()
    steps = steps.sort_values(["proxy_address", "seq"])
    steps["new_impl"] = steps["new_impl"].str.lower()
    steps = steps[steps["new_impl"].str.len().eq(42)]
    repeated = steps["proxy_address"].eq(steps["proxy_address"].shift()) & steps["new_impl"].eq(steps["new_impl"].shift())
    sequences = steps[~repeated].groupby("proxy_address")["new_impl"].agg(tuple).rename("steps")
    frame = frame.merge(sequences, on="proxy_address", how="left", validate="one_to_one")
    if frame["steps"].isna().any() or frame["steps"].map(len).ne(frame["n_impls"]).any():
        raise ValueError("Reconstructed sequence lengths differ from the legacy history counters")

    cells = []
    for row in frame.itertuples(index=False):
        # The legacy counter increments for every later step once a first
        # nonempty ABI has been seen, including later steps with missing ABIs.
        later_steps = row.steps[len(row.steps) - row.n_transitions:]
        if row.interface_break not in (0, 1) or not 0 < row.n_transitions < row.n_impls:
            raise ValueError("Legacy row violates the history inclusion rule")
        if not 0 <= row.n_unverified_impls < row.n_impls:
            raise ValueError("Invalid historical ABI availability")
        cells.append({
            "history_type": "direct" if pd.isna(row.via_beacon) else "beacon",
            "observed_all_function_flag": int(row.interface_break),
            "verified_steps": row.n_impls - row.n_unverified_impls,
            "all_steps_verified": int(row.n_unverified_impls == 0),
            "later_callable_witness": int(any(step in witnesses for step in later_steps)),
        })
    keys = list(cells[0])
    return pd.DataFrame(cells).groupby(keys).size().reset_index(name="histories").to_dict("records")


def summarize(cells, archived_nonview):
    counts = dict(legacy_histories=0, definitely_comparable_flagged=0, definitely_comparable_unflagged=0,
                  witnessed_unflagged_direct=0, witnessed_unflagged_beacon=0, definitely_unpaired_one_step=0,
                  remaining_unknown=0)
    for row in cells:
        n = int(row["histories"])
        flag = int(row["observed_all_function_flag"])
        one_step = int(row["verified_steps"]) == 1
        all_verified = int(row["all_steps_verified"])
        witness = int(row["later_callable_witness"])
        if one_step and flag:
            raise ValueError("One verified step cannot produce an observed loss")
        counts["legacy_histories"] += n
        if flag:
            counts["definitely_comparable_flagged"] += n
        elif one_step:
            counts["definitely_unpaired_one_step"] += n
        elif all_verified and witness:
            counts["definitely_comparable_unflagged"] += n
            counts["witnessed_unflagged_" + row["history_type"]] += n
        else:
            counts["remaining_unknown"] += n
    k = counts["definitely_comparable_flagged"]
    lower = k + counts["definitely_comparable_unflagged"]
    upper = counts["legacy_histories"] - counts["definitely_unpaired_one_step"]
    if lower + counts["remaining_unknown"] != upper:
        raise ValueError("Opportunity cells do not partition the original frame")
    if not 0 <= archived_nonview <= k <= lower <= upper:
        raise ValueError("Inconsistent numerator or coverage range")
    counts.update(comparable_histories_min=lower, comparable_histories_max=upper,
                  observed_all_function_flags=k, archived_nonview_flags=archived_nonview,
                  all_flag_pct_range=[round(100 * k / upper, 2), round(100 * k / lower, 2)],
                  nonview_flag_pct_range_conditional_on_archived_count=[
                      round(100 * archived_nonview / upper, 2), round(100 * archived_nonview / lower, 2)])
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--archive", type=Path, help="Public replication_artifact_v11_github.zip")
    source.add_argument("--projection", type=Path, default=HERE / "paired_opportunity_cells.csv")
    parser.add_argument("--write-projection", type=Path)
    parser.add_argument("--archived-nonview", type=int, default=3319, help="Full-E7 count reported on the legacy cohort")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.archive:
        import pandas as pd
        with zipfile.ZipFile(args.archive) as archive:
            def read_table(name, columns):
                return pd.read_parquet(io.BytesIO(archive.read(f"data/processed/{name}.parquet")), columns=columns)
            cells = project(archive, read_table)
    else:
        with args.projection.open() as handle:
            cells = list(csv.DictReader(handle))
    if args.write_projection:
        with args.write_projection.open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(cells[0]))
            writer.writeheader()
            writer.writerows(cells)
    payload = json.dumps(summarize(cells, args.archived_nonview), indent=2) + "\n"
    if args.output:
        args.output.write_text(payload)
    print(payload, end="")
