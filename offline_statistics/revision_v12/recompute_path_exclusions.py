"""Reproduce the frozen-path exclusions in the v12 manuscript, using v11.0 inputs.

Run with pandas, numpy and pyarrow installed:
    python recompute_path_exclusions.py --processed /path/to/v11/data/processed

Outputs aggregate path and concentration counts to stdout.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def summarize(records, group_column):
    weights = records.groupby(group_column)["mce_lower_bound"].sum()
    weights = weights[weights > 0].sort_values(ascending=False)
    half_weight = weights.sum() / 2
    return int(np.searchsorted(weights.cumsum().to_numpy(), half_weight) + 1)


def main(directory):
    controls = pd.read_parquet(
        directory / "controllers.parquet",
        columns=["proxy_address", "resolution_path", "controller_address"],
    )
    risk = pd.read_parquet(
        directory / "risk_metrics.parquet", columns=["proxy_address", "mce_lower_bound"]
    )
    for data in (controls, risk):
        data["proxy_address"] = data["proxy_address"].str.lower()
    records = controls.merge(risk, on="proxy_address", how="left", validate="one_to_one")
    records = records.loc[records["controller_address"].notna()].copy()
    paths = records["resolution_path"]
    records["first_address"] = paths.str.extract(
        r"(?:beacon|admin|uups-owner|uups-admin-role|owner):(0x[0-9a-fA-F]{40})",
        expand=False,
    ).str.lower()
    records["final_address"] = records["controller_address"].str.lower()
    required = ["first_address", "final_address", "mce_lower_bound"]
    if records[required].isna().any().any():
        raise ValueError("Every attributed record needs both grouping addresses and a weight.")

    role = paths.str.contains("uups-admin-role", regex=False)
    owner_hop = paths.str.contains("-> owner:", regex=False)
    uups_wrapper = paths.str.contains("uups-", regex=False) & owner_hop
    beacon_stop = paths.str.contains("-> beacon:", regex=False) & ~owner_hop
    print(f"Default-admin role records: {role.sum()}")
    print(f"UUPS wrapper records: {uups_wrapper.sum()}")
    print(f"Role records with a later owner hop: {(role & uups_wrapper).sum()}")
    print(f"Beacon-stop records: {beacon_stop.sum()}")
    subsets = {
        "All attributed records": records,
        "Exclude all default-admin role records": records.loc[~role],
        "Exclude UUPS wrapper records": records.loc[~uups_wrapper],
        "Exclude role, UUPS wrapper and beacon stop": records.loc[~(role | uups_wrapper | beacon_stop)],
    }
    for name, subset in subsets.items():
        first = summarize(subset, "first_address")
        final = summarize(subset, "final_address")
        print(f"{name}: n={len(subset)}, first N50={first}, final N50={final}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--processed", type=Path, default=Path("data/processed"))
    main(parser.parse_args().processed)
