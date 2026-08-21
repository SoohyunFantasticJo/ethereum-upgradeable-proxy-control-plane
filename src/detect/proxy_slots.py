"""
EIP-1967 proxy detection.

For each candidate address:
  1. eth_getCode -> is it a contract at all?
  2. read implementation / admin / beacon slots
  3. classify proxy_type from which slots are populated

Classification (MVP heuristic, refined in later phases):
  - has beacon slot              -> "Beacon"
  - has impl + admin slot        -> "Transparent" (admin slot is the TP marker)
  - has impl, no admin           -> "UUPS" (upgrade logic lives in impl; needs
                                    ABI confirmation in Phase 2, flagged here)
  - contract but no EIP-1967     -> "Custom/Opaque"
  - not a contract               -> "EOA/NonContract"

These labels are provisional. UUPS vs Transparent is ultimately confirmed in
controller resolution (Phase 2) by inspecting the implementation ABI for
upgradeTo / _authorizeUpgrade. We record raw slot evidence so the call can be
revisited without re-querying the chain.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, asdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from collect.rpc_client import RPCClient, slot_to_address  # noqa: E402

_slots = yaml.safe_load((ROOT / "config" / "proxy_slots.yaml").read_text())
IMPL_SLOT = _slots["eip1967"]["implementation"]
ADMIN_SLOT = _slots["eip1967"]["admin"]
BEACON_SLOT = _slots["eip1967"]["beacon"]

# Legacy / alternative slots, tried only as fallback when EIP-1967 impl is empty.
LEGACY_IMPL_SLOT = _slots["oz_legacy"]["implementation"]
LEGACY_ADMIN_SLOT = _slots["oz_legacy"]["admin"]
EIP1822_IMPL_SLOT = _slots["eip1822"]["implementation"]


@dataclass
class ProxyRecord:
    proxy_address: str
    is_contract: bool
    implementation_address: str | None
    admin_address: str | None
    beacon_address: str | None
    proxy_type: str
    has_eip1967_impl: bool
    has_eip1967_admin: bool
    has_eip1967_beacon: bool
    detection_method: str = "eip1967_slot_probe"


def classify(is_contract: bool, impl, admin, beacon, standard: str) -> str:
    """standard is one of: eip1967, oz_legacy, eip1822, none."""
    if not is_contract:
        return "EOA/NonContract"
    if beacon is not None:
        return "Beacon"
    if impl is None:
        return "Custom/Opaque"
    # impl present from here
    if standard == "oz_legacy":
        # ZeppelinOS AdminUpgradeabilityProxy is the Transparent ancestor
        return "Transparent"
    if standard == "eip1822":
        return "UUPS"
    # eip1967: admin slot distinguishes Transparent (has admin) from UUPS (none)
    if admin is not None:
        return "Transparent"
    return "UUPS"  # provisional; confirm via impl ABI in Phase 2


def detect(rpc: RPCClient, address: str) -> ProxyRecord:
    is_contract = rpc.is_contract(address)
    impl = admin = beacon = None
    standard = "none"
    method = "eip1967_slot_probe"

    if is_contract:
        # 1) EIP-1967 (primary)
        impl = slot_to_address(rpc.get_storage_at(address, IMPL_SLOT))
        admin = slot_to_address(rpc.get_storage_at(address, ADMIN_SLOT))
        beacon = slot_to_address(rpc.get_storage_at(address, BEACON_SLOT))
        if impl is not None or beacon is not None:
            standard = "eip1967"
        else:
            # 2) ZeppelinOS legacy fallback (USDC, early Lido, ...)
            limpl = slot_to_address(rpc.get_storage_at(address, LEGACY_IMPL_SLOT))
            if limpl is not None:
                impl = limpl
                admin = slot_to_address(rpc.get_storage_at(address, LEGACY_ADMIN_SLOT))
                standard = "oz_legacy"
                method = "oz_legacy_slot_probe"
            else:
                # 3) EIP-1822 PROXIABLE fallback
                impl1822 = slot_to_address(rpc.get_storage_at(address, EIP1822_IMPL_SLOT))
                if impl1822 is not None:
                    impl = impl1822
                    standard = "eip1822"
                    method = "eip1822_slot_probe"

    ptype = classify(is_contract, impl, admin, beacon, standard)
    return ProxyRecord(
        proxy_address=address,
        is_contract=is_contract,
        implementation_address=impl,
        admin_address=admin,
        beacon_address=beacon,
        proxy_type=ptype,
        has_eip1967_impl=(standard == "eip1967" and impl is not None),
        has_eip1967_admin=(standard == "eip1967" and admin is not None),
        has_eip1967_beacon=beacon is not None,
        detection_method=method,
    )


if __name__ == "__main__":
    import argparse
    import csv

    import pandas as pd

    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(ROOT / "data" / "known_proxies.csv"))
    ap.add_argument("--output", default=str(ROOT / "data" / "processed" / "proxies.parquet"))
    ap.add_argument("--smoke-test", action="store_true", help="run on built-in known list")
    args = ap.parse_args()

    rpc = RPCClient()
    print(f"RPC endpoint: {rpc.url}\n")

    rows = []
    expected = {}
    with open(args.input) as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows_in = r["address"]
            expected[r["address"].lower()] = r.get("expected_type", "")
    with open(args.input) as f:
        reader = csv.DictReader(f)
        addresses = [r["address"] for r in reader]

    hits = 0
    total_labeled = 0
    for addr in addresses:
        try:
            rec = detect(rpc, addr)
            rows.append(asdict(rec))
            exp = expected.get(addr.lower(), "")
            mark = ""
            if exp:
                total_labeled += 1
                if exp == rec.proxy_type:
                    hits += 1
                    mark = "OK"
                else:
                    mark = f"MISS (exp {exp})"
            print(f"{addr}  {rec.proxy_type:16s} {rec.detection_method:22s} {mark}")
        except Exception as e:
            print(f"{addr}  ERROR: {e}")

    df = pd.DataFrame(rows)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(args.output, index=False)
    print(f"\nWrote {len(df)} rows -> {args.output}")
    print("\nproxy_type counts:")
    print(df["proxy_type"].value_counts().to_string())
    if total_labeled:
        print(f"\naccuracy vs expected: {hits}/{total_labeled} = {hits/total_labeled:.0%}")
