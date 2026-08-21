"""
Backfill implementation_address for Beacon proxies.

BeaconProxy stores the IBeacon address in the beacon slot (not the impl slot).
The actual implementation is obtained by calling implementation() on the beacon
contract (UpgradeableBeacon). Without this, privilege-domain detection skips all
Beacon proxies (their implementation_address is null).

This reads proxies.parquet, for every Beacon proxy with a beacon_address but no
implementation_address, calls implementation() on the beacon, and writes the
resolved impl back into proxies.parquet. Cached + resumable.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from collect.rpc_client import RPCClient, slot_to_address  # noqa: E402

PROC = ROOT / "data" / "processed"
SEL_IMPL = "0x5c60da1b"  # implementation()


def main():
    proxies = pd.read_parquet(PROC / "proxies.parquet")
    proxies["proxy_address"] = proxies["proxy_address"].str.lower()

    mask = (
        (proxies["proxy_type"] == "Beacon")
        & (proxies["beacon_address"].notna())
        & (proxies["implementation_address"].isna())
    )
    todo_df = proxies[mask].copy()
    print(f"Beacon proxies needing impl backfill: {len(todo_df):,}")

    cache = ROOT / "data" / "interim" / "beacon_impl" / "beacon_impl_cache.jsonl"
    cache.parent.mkdir(parents=True, exist_ok=True)
    done = {}
    if cache.exists():
        for line in open(cache):
            try:
                r = json.loads(line)
                done[r["proxy_address"]] = r["implementation_address"]
            except Exception:
                pass

    todo = todo_df[~todo_df["proxy_address"].isin(done)]
    print(f"To resolve: {len(todo):,} (cached {len(done):,})")

    rpc = RPCClient()
    t0 = time.time()
    with open(cache, "a") as cf:
        for i, (_, r) in enumerate(todo.iterrows(), 1):
            beacon = r["beacon_address"]
            impl = None
            try:
                raw = rpc.try_call(beacon, SEL_IMPL)
                impl = slot_to_address(raw) if raw else None
            except Exception:
                impl = None
            cf.write(json.dumps({
                "proxy_address": r["proxy_address"],
                "beacon_address": beacon,
                "implementation_address": impl,
            }) + "\n")
            cf.flush()
            done[r["proxy_address"]] = impl
            if i % 50 == 0 or i == len(todo):
                rate = i / (time.time() - t0)
                eta = (len(todo) - i) / rate if rate else 0
                print(f"  {i:,}/{len(todo):,} ({rate:.1f}/s, ETA {eta/60:.1f}m)")

    # write resolved impls back into proxies.parquet
    n_filled = 0
    impl_map = {k: v for k, v in done.items() if v}
    def fill(row):
        nonlocal n_filled
        if row["proxy_address"] in impl_map and pd.isna(row["implementation_address"]):
            n_filled += 1
            return impl_map[row["proxy_address"]]
        return row["implementation_address"]
    proxies["implementation_address"] = proxies.apply(fill, axis=1)
    proxies.to_parquet(PROC / "proxies.parquet", index=False)

    resolved = sum(1 for v in done.values() if v)
    print(f"\nResolved impl for {resolved:,} / {len(done):,} beacons")
    print(f"Filled into proxies.parquet: {n_filled:,}")
    print(f"Beacon proxies still without impl: {len(done) - resolved:,}")


if __name__ == "__main__":
    main()
