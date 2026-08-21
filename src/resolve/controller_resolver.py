"""
Phase 2: Controller resolution.

For each detected proxy, follow the upgrade-authority chain to a terminal
controller and classify it. The question this answers: who can actually push
an upgrade?

Resolution model
----------------
Transparent proxy:
    proxy --admin_slot--> admin address
    admin is often a ProxyAdmin contract --owner()--> terminal owner
    (or admin is directly an EOA/Safe/Timelock)

UUPS proxy:
    upgrade authority lives in the implementation. We probe the PROXY address
    (state lives there) for owner()/role getters, since UUPS calls execute in
    proxy context.

Terminal controller types:
    EOA            - not a contract
    Safe           - getOwners()+getThreshold() succeed (Gnosis Safe multisig)
    Timelock       - getMinDelay() succeeds (OZ TimelockController)
    DAO/Governor   - timelock()+votingDelay() succeed (OZ Governor)
    Contract/Other - a contract but none of the above signatures match
    Unknown        - could not resolve

We record a resolution_path (the hops taken) and ACT (admin control type) and,
for Safe/Timelock, their parameters (threshold, owner count, delay).

control_edges are emitted for graph reconstruction (Fig. 3): proxy->admin,
admin->owner, etc.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, asdict, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from collect.rpc_client import RPCClient, slot_to_address  # noqa: E402

# function selectors (keccak[:4], verified)
SEL = {
    "owner": "0x8da5cb5b",
    "getOwners": "0xa0e67e2b",
    "getThreshold": "0xe75235b8",
    "getMinDelay": "0xf27a0c92",
    "timelock": "0xd33219b4",
    "votingDelay": "0x3932abb1",
    "getProxyAdmin": "0xf3b7dead",  # getProxyAdmin(address)
    "getRoleMemberCount": "0xca15c873",  # getRoleMemberCount(bytes32)
    "getRoleMember": "0x9010d07c",       # getRoleMember(bytes32,uint256)
}

DEFAULT_ADMIN_ROLE = "0x" + "00" * 32


def _uups_authority(rpc, proxy_address):
    """Resolve UUPS upgrade authority.

    UUPS gates _authorizeUpgrade via either Ownable (owner()) or AccessControl
    (onlyRole). Empirically UPGRADER_ROLE is almost never used (~0.3%); the
    real holder is owner() (~60%) or DEFAULT_ADMIN_ROLE (~7%). ~36% expose
    neither and are 'opaque' (custom/unverified authorization) — not resolvable
    via RPC. Returns (node_address, tag) where tag in
    {owner, default_admin_role, opaque}.
    """
    owner = _decode_address(rpc.try_call(proxy_address, SEL["owner"]))
    if owner and owner != ZERO:
        return owner, "owner"
    # AccessControl: DEFAULT_ADMIN_ROLE administers upgrades when no owner()
    cnt_raw = rpc.try_call(proxy_address,
                           SEL["getRoleMemberCount"] + DEFAULT_ADMIN_ROLE[2:])
    try:
        cnt = int(cnt_raw, 16) if cnt_raw and cnt_raw != "0x" else 0
    except Exception:
        cnt = 0
    if cnt and cnt > 0:
        m = rpc.try_call(proxy_address,
                         SEL["getRoleMember"] + DEFAULT_ADMIN_ROLE[2:] + format(0, "064x"))
        member = _decode_address(m)
        if member and member != ZERO:
            return member, "default_admin_role"
    return None, "opaque"

ZERO = "0x0000000000000000000000000000000000000000"


def _decode_address(ret: str | None) -> str | None:
    """Decode a single address return value (right-aligned in 32 bytes)."""
    return slot_to_address(ret) if ret else None


def _decode_uint(ret: str | None) -> int | None:
    if not ret:
        return None
    try:
        return int(ret, 16)
    except ValueError:
        return None


def _encode_address_arg(addr: str) -> str:
    """ABI-encode an address as 32-byte arg (no selector)."""
    return addr.lower().replace("0x", "").rjust(64, "0")


@dataclass
class ControllerRecord:
    proxy_address: str
    controller_address: str | None
    controller_type: str
    act: str  # admin control type label
    resolution_depth: int
    resolution_path: str
    safe_threshold: int | None = None
    safe_owner_count: int | None = None
    timelock_delay_hours: float | None = None
    confidence: str = "heuristic"


def probe_type(rpc: RPCClient, address: str) -> tuple[str, dict]:
    """Classify a single address by which known functions it answers.
    Returns (type, extra_params). Order matters: most specific first."""
    if not address or address == ZERO:
        return "Unknown", {}
    if not rpc.is_contract(address):
        return "EOA", {}

    extra = {}
    # Safe: getOwners + getThreshold
    owners = rpc.try_call(address, SEL["getOwners"])
    threshold = rpc.try_call(address, SEL["getThreshold"])
    if owners is not None and threshold is not None:
        # owners is a dynamic array; count = second 32-byte word (length)
        owner_count = None
        raw = owners[2:] if owners.startswith("0x") else owners
        if len(raw) >= 128:
            owner_count = int(raw[64:128], 16)
        extra["safe_owner_count"] = owner_count
        extra["safe_threshold"] = _decode_uint(threshold)
        return "Safe", extra

    # Timelock: getMinDelay
    delay = rpc.try_call(address, SEL["getMinDelay"])
    if delay is not None:
        secs = _decode_uint(delay)
        extra["timelock_delay_hours"] = (secs / 3600) if secs is not None else None
        # Governor often sits above a timelock
        if rpc.try_call(address, SEL["votingDelay"]) is not None:
            return "DAO/Governor", extra
        return "Timelock", extra

    # Governor without minDelay (votingDelay + timelock pointer)
    if rpc.try_call(address, SEL["votingDelay"]) is not None:
        return "DAO/Governor", extra

    return "Contract/Other", extra


def resolve(rpc: RPCClient, proxy_address: str, proxy_type: str,
            admin_address: str | None, beacon_address: str | None = None) -> ControllerRecord:
    path = [f"proxy:{proxy_address}"]
    depth = 0

    # Determine the first authority node.
    if proxy_type == "Beacon" and beacon_address:
        # BeaconProxy: proxy -> beacon slot -> UpgradeableBeacon contract.
        # The beacon's owner() (Ownable UpgradeableBeacon) holds upgrade authority.
        node = beacon_address
        path.append(f"beacon:{node}")
        depth = 1
    elif proxy_type in ("Transparent", "Beacon") and admin_address:
        node = admin_address
        path.append(f"admin:{node}")
        depth = 1
    elif proxy_type == "UUPS":
        # UUPS authority: owner() -> DEFAULT_ADMIN_ROLE -> opaque
        auth_node, tag = _uups_authority(rpc, proxy_address)
        if tag == "owner":
            node = auth_node
            path.append(f"uups-owner:{auth_node}")
            depth = 1
        elif tag == "default_admin_role":
            node = auth_node
            path.append(f"uups-admin-role:{auth_node}")
            depth = 1
        else:
            # opaque: no owner(), no enumerable admin role. Not resolvable.
            return ControllerRecord(
                proxy_address=proxy_address,
                controller_address=None,
                controller_type="UUPS-Opaque",
                act=None,
                resolution_depth=0,
                resolution_path="proxy:%s -> uups-opaque" % proxy_address,
                safe_threshold=None, safe_owner_count=None,
                timelock_delay_hours=None,
            )
        node_type, extra = probe_type(rpc, node)
        # the authority node itself may be a Safe/Timelock/ProxyAdmin contract
        if node_type in ("Contract/Other",):
            owner2 = _decode_address(rpc.try_call(node, SEL["owner"]))
            if owner2:
                path.append(f"owner:{owner2}")
                depth += 1
                node = owner2
                node_type, extra = probe_type(rpc, node)
        return ControllerRecord(
            proxy_address=proxy_address,
            controller_address=node,
            controller_type=node_type,
            act=node_type,
            resolution_depth=depth,
            resolution_path=" -> ".join(path),
            safe_threshold=extra.get("safe_threshold"),
            safe_owner_count=extra.get("safe_owner_count"),
            timelock_delay_hours=extra.get("timelock_delay_hours"),
        )
    else:
        node = admin_address or beacon_address or proxy_address

    node_type, extra = probe_type(rpc, node)

    # If the node is a ProxyAdmin/UpgradeableBeacon-like contract (Contract/Other)
    # try owner() to reach the terminal authority.
    if node_type in ("Contract/Other",):
        owner = _decode_address(rpc.try_call(node, SEL["owner"]))
        if owner:
            path.append(f"owner:{owner}")
            depth += 1
            node = owner
            node_type, extra = probe_type(rpc, node)

    return ControllerRecord(
        proxy_address=proxy_address,
        controller_address=node,
        controller_type=node_type,
        act=node_type,
        resolution_depth=depth,
        resolution_path=" -> ".join(path),
        safe_threshold=extra.get("safe_threshold"),
        safe_owner_count=extra.get("safe_owner_count"),
        timelock_delay_hours=extra.get("timelock_delay_hours"),
    )


if __name__ == "__main__":
    import argparse
    import json
    import time
    import pandas as pd

    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(ROOT / "data" / "processed" / "proxies.parquet"))
    ap.add_argument("--output", default=str(ROOT / "data" / "processed" / "controllers.parquet"))
    ap.add_argument("--delay", type=float, default=0.05)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    cache = ROOT / "data" / "interim" / "controller_resolution" / "controller_cache.jsonl"
    cache.parent.mkdir(parents=True, exist_ok=True)

    done = set()
    if cache.exists():
        for line in open(cache):
            try:
                done.add(json.loads(line)["proxy_address"].lower())
            except Exception:
                pass

    df = pd.read_parquet(args.input)
    # only resolve actual proxies (skip Custom/Opaque, EOA)
    df = df[df["proxy_type"].isin(["Transparent", "UUPS", "Beacon"])]
    todo = df[~df["proxy_address"].str.lower().isin(done)]
    if args.limit:
        todo = todo.head(args.limit)

    rpc = RPCClient()
    print(f"RPC: {rpc.url}")
    print(f"Proxies to resolve: {len(todo):,} (already done: {len(done):,})\n")

    t0 = time.time()
    with open(cache, "a") as cf:
        for i, (_, row) in enumerate(todo.iterrows(), 1):
            try:
                rec = resolve(rpc, row["proxy_address"], row["proxy_type"],
                              row.get("admin_address"), row.get("beacon_address"))
                cf.write(json.dumps(asdict(rec)) + "\n")
            except Exception as e:
                cf.write(json.dumps({"proxy_address": row["proxy_address"], "error": str(e)}) + "\n")
            cf.flush()
            if i % 50 == 0 or i == len(todo):
                rate = i / (time.time() - t0)
                eta = (len(todo) - i) / rate if rate else 0
                print(f"  {i:,}/{len(todo):,}  ({rate:.1f}/s, ETA {eta/60:.1f}m)")
            if args.delay:
                time.sleep(args.delay)

    rows = [json.loads(l) for l in open(cache) if '"error"' not in l]
    out = pd.DataFrame(rows)
    out.to_parquet(args.output, index=False)
    print(f"\nWrote {len(out):,} -> {args.output}")
    print("\ncontroller_type distribution:")
    print(out["controller_type"].value_counts().to_string())
