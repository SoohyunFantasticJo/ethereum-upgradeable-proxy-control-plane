"""Describe the first-to-final mapping and reproduce frozen-path exclusions.

Reads the public statistical inputs included with this manuscript. Writes only
counts and aggregate concentration measures. Each proxy contributes once.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def half_count(weights):
    ordered = np.sort(weights.to_numpy(dtype=float))[::-1]
    return int(np.searchsorted(ordered.cumsum(), ordered.sum() / 2) + 1)


def read_grouping_data(inputs):
    controls = pd.read_csv(inputs / "controllers.csv.gz",
                           usecols=["proxy_address", "controller_address", "resolution_path"])
    risk = pd.read_csv(inputs / "risk_metrics.csv.gz", usecols=["proxy_address", "mce_lower_bound"],
                       float_precision="round_trip")
    for frame in (controls, risk):
        frame["proxy_address"] = frame["proxy_address"].str.lower()
    data = controls.dropna(subset=["controller_address"]).merge(
        risk, on="proxy_address", how="left", validate="one_to_one")
    path = data["resolution_path"]
    data["first"] = path.str.extract(
        r"(?:beacon|admin|uups-owner|uups-admin-role|owner):(0x[0-9a-fA-F]{40})",
        expand=False).str.lower()
    data["final"] = data["controller_address"].str.lower()
    if data["first"].isna().any() or not data["mce_lower_bound"].gt(0).all():
        raise ValueError("Missing grouping key or non-positive weight")
    return data


def main(inputs, output):
    data = read_grouping_data(inputs)
    path = data["resolution_path"]
    role = path.str.contains("uups-admin-role", regex=False)
    hop = path.str.contains("-> owner:", regex=False)
    uups_owner = path.str.contains("uups-", regex=False)
    beacon = path.str.contains("-> beacon:", regex=False)
    subsets = {"all": data, "exclude_role": data.loc[~role],
               "exclude_role_uups_wrapper_beacon_stop": data.loc[~(role | (uups_owner & hop) | (beacon & ~hop))]}
    rows = []
    for label, group in subsets.items():
        destinations = group.groupby("first").final.nunique()
        origins = group.groupby("final")["first"].nunique()
        rows.append({
            "record_set": label, "records": len(group),
            "first_keys": len(destinations), "final_keys": len(origins),
            "first_keys_splitting": int(destinations.gt(1).sum()),
            "final_keys_merging": int(origins.gt(1).sum()),
            "largest_number_of_first_keys_merged": int(origins.max()),
            "first_n50": half_count(group.groupby("first").mce_lower_bound.sum()),
            "final_n50": half_count(group.groupby("final").mce_lower_bound.sum())})
    output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output, index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=ROOT / "offline_statistics" / "inputs")
    parser.add_argument("--output", type=Path, default=ROOT / "revision_v13" / "address_grouping.csv")
    args = parser.parse_args()
    main(args.inputs, args.output)
