"""Recompute address-grouping diagnostics for the archived 189-record source/RPC follow-up.

The default command reads a de-identified projection from Online Resource 1.
With --release-zip, it rebuilds the projection from the public v11.0 follow-up
and the same proxy-level grouping keys and baseline MCE used in Table 14.
"""
import argparse
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

from wrapper_grouping import ROOT, concentration, read_grouping_data


HERE = Path(__file__).resolve().parent
ARCHIVE_MEMBER = "data/experiments/exp3_independent_address_recheck_189.csv"
DECIDABLE = {"SAME_ADDRESS", "DIFFERENT_ADDRESS"}
KEYS = ["first", "final", "rechecked_candidate"]


def build_projection(release, inputs):
    with ZipFile(release) as archive:
        matches = [name for name in archive.namelist() if
                   name == ARCHIVE_MEMBER or name.endswith("/" + ARCHIVE_MEMBER)]
        if len(matches) != 1:
            raise ValueError(f"Expected one copy of {ARCHIVE_MEMBER}; found {len(matches)}")
        with archive.open(matches[0]) as source:
            checked = pd.read_csv(source)
    if checked["impl"].str.lower().duplicated().any():
        raise ValueError("The recheck must have one representative per implementation")
    checked["proxy_address"] = checked["proxy_address"].str.lower()
    baseline = read_grouping_data(inputs)
    data = checked.merge(baseline[["proxy_address", "first", "final", "mce_lower_bound"]],
                         on="proxy_address", how="left", validate="one_to_one")
    if data[["first", "final", "mce_lower_bound"]].isna().any().any():
        raise ValueError("Every follow-up row must match an attributed proxy with a weight")
    data["rechecked_candidate"] = data["upgrade_controller"].str.lower()
    decidable = data["address_verdict"].isin(DECIDABLE)
    if not decidable.equals(data["rechecked_candidate"].notna()):
        raise ValueError("Recheck verdict and candidate availability disagree")
    projection = pd.DataFrame({
        "proxy_type": data["proxy_type"],
        "proxyadmin_owner_path_recheck": data["resolution_status"].eq("ok_via_proxyadmin").astype(int),
        "source_onlyowner_recheck": data["uups_authorize_check"].eq("ONLY_OWNER").astype(int),
        "decidable": decidable.astype(int),
        "same_operational_owner_rechecked_candidate": data["address_verdict"].eq("SAME_ADDRESS").where(decidable).astype("Int64"),
        "block": data["snapshot_block"],
        "baseline_mce": data["mce_lower_bound"],
    })
    # All three keys use the same temporary token for equal addresses.
    # First occurrence in the frozen row and column order determines the token.
    ordered_addresses = pd.concat([data[key] for key in KEYS]).dropna().unique()
    tokens = {address: index for index, address in enumerate(ordered_addresses, start=1)}
    for key in KEYS:
        projection[key] = data[key].map(tokens).astype("Int64")
    return projection


def measure(data):
    decidable = data.loc[data["decidable"].eq(1)].copy()
    if not decidable[KEYS].notna().all().all() or not decidable["baseline_mce"].gt(0).all():
        raise ValueError("Paired analyses require all three keys and a positive weight")
    if not decidable.loc[decidable["proxy_type"].eq("UUPS"), "source_onlyowner_recheck"].eq(1).all():
        raise ValueError("Expected source-observed onlyOwner among the decidable UUPS rows")
    scopes = {
        "all_decidable": decidable,
        "transparent_decidable": decidable.loc[decidable["proxy_type"].eq("Transparent")],
        "transparent_proxyadmin_owner_recheck": decidable.loc[decidable["proxyadmin_owner_path_recheck"].eq(1)],
        "uups_source_onlyowner_decidable": decidable.loc[decidable["proxy_type"].eq("UUPS")],
        "beacon_decidable": decidable.loc[decidable["proxy_type"].eq("Beacon")],
    }
    rows = []
    for label, group in scopes.items():
        row = {
            "scope": label,
            "records": len(group),
            "same_frozen_final_rechecked_candidate": int(group["final"].eq(group["rechecked_candidate"]).sum()),
            "same_operational_owner_rechecked_candidate": int(group["same_operational_owner_rechecked_candidate"].sum()),
            "different_frozen_first_final": int(group["first"].ne(group["final"]).sum()),
        }
        for key in KEYS:
            summary = concentration(group[key], group["baseline_mce"])
            row[key + "_addresses"] = summary["addresses"]
            row[key + "_n50"] = summary["n50"]
        rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release-zip", type=Path, help="Rebuild from the public v11.0 release ZIP.")
    parser.add_argument("--inputs", type=Path, default=ROOT / "offline_statistics" / "inputs")
    parser.add_argument("--projection", type=Path, default=HERE / "source_recheck_projection.csv",
                        help="Read this projection (or rebuild it when --release-zip is set).")
    parser.add_argument("--output", type=Path, default=HERE / "source_recheck_grouping.csv")
    args = parser.parse_args()
    if args.release_zip is not None:
        frozen = build_projection(args.release_zip, args.inputs)
        args.projection.parent.mkdir(parents=True, exist_ok=True)
        frozen.to_csv(args.projection, index=False)
    else:
        frozen = pd.read_csv(args.projection, float_precision="round_trip")
    results = measure(frozen)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.output, index=False)
