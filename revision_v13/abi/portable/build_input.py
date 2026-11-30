"""Project the published v11.0 evidence into the address-free v13 portable input."""
import argparse
import csv
import gzip
import io
import json
from pathlib import Path
import random
import sys
import zipfile

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from recompute_covered_scores import read_verified_sets


def local_ids(values, seed):
    keys = sorted(set(values))
    random.Random(seed).shuffle(keys)
    return {value: index for index, value in enumerate(keys)}


def project(archive, read):
    # Validate the SHA-256 digest for every endpoint ABI before replacing selectors.
    interfaces = read_verified_sets(archive)
    function_id = local_ids((s for full, _ in interfaces.values() for s in full), 27)
    implementation_id = local_ids(interfaces, 28)
    encoded = {}
    for key, (all_functions, nonview) in interfaces.items():
        encoded[implementation_id[key]] = {
            "all": sorted(function_id[s] for s in all_functions),
            "nonview": sorted(function_id[s] for s in nonview),
        }
    panel = list(csv.DictReader(io.StringIO(archive.read("manifests/exp2_evidence_index.csv").decode())))
    proxy_addresses = {p["proxy_address"].lower() for p in panel}

    pop = read("data/processed/upgrades_population", ["proxy_address", "via_beacon"])
    mis = read("data/processed/mis_components", ["proxy_address", "n_impls", "n_unverified_impls", "interface_break"])
    steps = read("data/processed/upgrade_events_population_long", ["proxy_address", "seq", "new_impl"])
    score_fields = ["ufp_new", "unverified_new_impl", "exposure_base", "ib_new", "mis_after", "csw_after", "mce_after"]
    axis_fields = ["cci_a", "glr", "pbs"]
    baseline = read("data/revision_analyses/a4rv2_proxy_level", ["proxy_address", "controller_address"] + score_fields)
    axes = read("data/processed/risk_metrics", ["proxy_address"] + axis_fields)
    for df in (pop, mis, steps, baseline, axes):
        df["proxy_address"] = df["proxy_address"].str.lower()
    direct = pop[pop["via_beacon"].isna()].drop_duplicates("proxy_address")
    steps = steps.sort_values(["proxy_address", "seq"]).dropna(subset="new_impl").copy()
    steps["new_impl"] = steps["new_impl"].str.lower()
    steps = steps.loc[steps["new_impl"].str.len().eq(42)]
    same = steps["proxy_address"].eq(steps["proxy_address"].shift()) & steps["new_impl"].eq(steps["new_impl"].shift())
    seq = steps.loc[~same].groupby("proxy_address")["new_impl"].agg(tuple).rename("steps")
    h = direct.merge(mis, on="proxy_address", validate="one_to_one").merge(seq, on="proxy_address", validate="one_to_one")
    h = h[h["n_impls"].ge(2) & h["steps"].map(len).eq(h["n_impls"])].copy()
    h = h[h["steps"].map(lambda q: all(k in interfaces and bool(interfaces[k][0]) for k in q))]
    if h["n_unverified_impls"].ne(0).any():
        raise ValueError("Frozen history contains an implementation recorded as unavailable")
    score = baseline.merge(axes, on="proxy_address", validate="one_to_one").set_index("proxy_address")
    proxy_addresses.update(h["proxy_address"])
    proxy_id = local_ids(proxy_addresses, 29)
    used = score.loc[score.index.intersection(h["proxy_address"])]
    group_id = local_ids(used["controller_address"].dropna().str.lower(), 30)
    records = []
    for hist in h.itertuples(index=False):
        rec = {"record": proxy_id[hist.proxy_address], "implementations": [implementation_id[s] for s in hist.steps],
               "legacy_all_function_flag": int(hist.interface_break)}
        if hist.proxy_address in score.index:
            s = score.loc[hist.proxy_address]
            rec["group"] = None if pd.isna(s["controller_address"]) else group_id[s["controller_address"].lower()]
            rec["score"] = {field: None if pd.isna(s[field]) else float(s[field]) for field in score_fields + axis_fields}
        records.append(rec)
    pairs = [{"record": proxy_id[p["proxy_address"].lower()],
              "old": implementation_id[p["impl_old"].lower()],
              "new": implementation_id[p["impl_new"].lower()]} for p in panel]
    return {
        "schema": 1,
        "interfaces": [encoded[i] for i in range(len(encoded))],
        "selected_pairs": sorted(pairs, key=lambda p: (p["record"], p["old"], p["new"])),
        "covered_direct_records": sorted(records, key=lambda r: r["record"]),
    }


def write_input(dataset, path):
    payload = (json.dumps(dataset, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as out:
        with gzip.GzipFile(filename="", fileobj=out, mode="wb", compresslevel=9, mtime=0) as compressed:
            compressed.write(payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v11_zip", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with zipfile.ZipFile(args.v11_zip) as archive:
        def read(stem, columns):
            return pd.read_parquet(io.BytesIO(archive.read(stem + ".parquet")), columns=columns)
        write_input(project(archive, read), args.output)
