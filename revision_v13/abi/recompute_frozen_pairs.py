"""Compare selector loss on the 100 archived transition ABI pairs, using no RPC calls."""
import argparse
import csv
from functools import cache
import hashlib
import io
import json
from pathlib import Path
import zipfile

from keccak_pure import keccak256

assert keccak256(b"transfer(address,uint256)")[:4].hex() == "a9059cbb"


@cache
def selector(signature):
    return keccak256(signature.encode("utf-8"))[:4]


def canonical_type(parameter):
    name = parameter["type"]
    if name.startswith("tuple"):
        types = ",".join(canonical_type(p) for p in parameter["components"])
        return f"({types}){name[5:]}"
    return name


def function_sets(abi):
    all_functions = set()
    nonview_functions = set()
    for entry in abi:
        if entry["type"] == "function":
            types = ",".join(canonical_type(p) for p in entry["inputs"])
            key = selector(f"{entry['name']}({types})")
            all_functions.add(key)
            if entry.get("stateMutability") not in {"view", "pure"} and entry.get("constant") is not True:
                nonview_functions.add(key)
    return all_functions, nonview_functions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Public replication_artifact_v11_github.zip")
    parser.add_argument("output", type=Path, help="Aggregate CSV to create")
    args = parser.parse_args()
    counts = dict(frozen_pairs=0, available_pairs=0, all_function_flags=0, nonview_flags=0,
                  readonly_only_flags=0, unflagged_pairs=0, mutability_demotion_without_selector_loss=0)
    proxies, proxies_all, proxies_nonview = set(), set(), set()
    with zipfile.ZipFile(args.archive) as archive:
        index = csv.DictReader(io.StringIO(archive.read("manifests/exp2_evidence_index.csv").decode()))
        for item in index:
            counts["frozen_pairs"] += 1
            sets = []
            for side in ("old", "new"):
                name = f"frozen_evidence/abi_pairs_100/{item['transition_id']}/{side}_abi.json"
                raw = archive.read(name)
                if hashlib.sha256(raw).hexdigest() != item[side + "_abi_sha256"]:
                    raise ValueError(f"Digest does not match for {name}")
                sets.append(function_sets(json.loads(raw)))
            (old, old_nonview), (new, new_nonview) = sets
            if old and new:
                record = item["proxy_address"].lower()
                proxies.add(record)
                counts["available_pairs"] += 1
                all_loss = bool(old - new)
                nonview_loss = bool(old_nonview - new)
                if all_loss:
                    proxies_all.add(record)
                if nonview_loss:
                    proxies_nonview.add(record)
                counts["all_function_flags"] += int(all_loss)
                counts["nonview_flags"] += int(nonview_loss)
                counts["readonly_only_flags"] += int(all_loss and not nonview_loss)
                counts["unflagged_pairs"] += int(not all_loss)
                counts["mutability_demotion_without_selector_loss"] += int(
                    bool((old_nonview & new) - new_nonview) and not all_loss
                )
    if counts["frozen_pairs"] != 100:
        raise ValueError("Unexpected size of the archived audit panel")
    counts["represented_proxy_keys_among_available_pairs"] = len(proxies)
    counts["represented_proxy_keys_with_flagged_selected_pair_all"] = len(proxies_all)
    counts["represented_proxy_keys_with_flagged_selected_pair_nonview"] = len(proxies_nonview)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=counts)
        writer.writeheader()
        writer.writerow(counts)
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
