"""
Propagate Beacon upgrade history to the proxies that reference each beacon.

BeaconProxy instances do NOT emit their own Upgraded events; the shared
UpgradeableBeacon contract does. So upgrades.parquet (keyed by proxy address)
has no lineage for Beacon proxies. This means MIS (interface_break /
unverified_new_impl) was never computed for Beacon proxies, and their
complete-case MCE was missing.

This script:
  1. reads the existing upgrades.parquet (which already contains the beacon
     addresses' own Upgraded history, collected in the full-history phase)
  2. for each Beacon proxy, looks up its beacon_address's lineage
  3. writes proxy-keyed rows carrying the beacon's upgrade_count + lineage
  4. merges these into upgrades.parquet (proxy rows that previously had no
     history now carry their beacon's history)

After this, abi_diff and risk_metrics treat Beacon proxies correctly: their
implementation lineage is the beacon's lineage, shared across all proxies that
point at the same beacon.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"


def main():
    proxies = pd.read_parquet(PROC / "proxies.parquet")
    proxies["proxy_address"] = proxies["proxy_address"].str.lower()
    proxies["beacon_address"] = proxies["beacon_address"].str.lower()

    upg = pd.read_parquet(PROC / "upgrades.parquet")
    upg["proxy_address"] = upg["proxy_address"].str.lower()

    # lineage keyed by beacon address (beacon's own Upgraded history)
    beacon_hist = upg.set_index("proxy_address")

    beacon_proxies = proxies[
        (proxies["proxy_type"] == "Beacon") & (proxies["beacon_address"].notna())
    ][["proxy_address", "beacon_address"]]
    print(f"Beacon proxies: {len(beacon_proxies):,}")
    print(f"Unique beacons: {beacon_proxies['beacon_address'].nunique():,}")

    new_rows = []
    matched_beacons = 0
    for _, r in beacon_proxies.iterrows():
        beacon = r["beacon_address"]
        if beacon in beacon_hist.index:
            h = beacon_hist.loc[beacon]
            # if duplicate beacon rows, take first
            if isinstance(h, pd.DataFrame):
                h = h.iloc[0]
            new_rows.append({
                "proxy_address": r["proxy_address"],
                "upgrade_count": int(h["upgrade_count"]),
                "first_upgrade_ts": h["first_upgrade_ts"],
                "last_upgrade_ts": h["last_upgrade_ts"],
                "lineage": h["lineage"],
                "via_beacon": beacon,
            })
            matched_beacons += 1
    print(f"Beacon proxies with propagated history: {matched_beacons:,}")

    prop = pd.DataFrame(new_rows)
    n_multi = (prop["upgrade_count"] >= 2).sum() if len(prop) else 0
    print(f"  of which >=2 upgrades (will get MIS): {n_multi:,}")

    # Merge: drop any existing rows for these proxies, then append propagated.
    if "via_beacon" not in upg.columns:
        upg["via_beacon"] = pd.NA
    prop_addrs = set(prop["proxy_address"]) if len(prop) else set()
    upg_kept = upg[~upg["proxy_address"].isin(prop_addrs)]
    merged = pd.concat([upg_kept, prop], ignore_index=True)

    # backup original then write
    backup = PROC / "upgrades_preBeacon.parquet"
    if not backup.exists():
        upg.to_parquet(backup, index=False)
        print(f"  backed up original -> {backup.name}")
    merged.to_parquet(PROC / "upgrades.parquet", index=False)
    print(f"Wrote upgrades.parquet: {len(merged):,} rows "
          f"(+{len(prop):,} beacon-propagated)")


if __name__ == "__main__":
    main()
