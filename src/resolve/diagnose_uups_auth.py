"""
Diagnose how UUPS proxies actually gate _authorizeUpgrade, on a sample, before
committing to a full re-resolution of ~19.5k UUPS proxies.

UUPS upgrade authority is NOT always owner(). Common patterns:
  - Ownable:        onlyOwner            -> owner()
  - AccessControl:  onlyRole(ROLE)       -> getRoleMember(ROLE, i)
                    where ROLE is often UPGRADER_ROLE or DEFAULT_ADMIN_ROLE
Some AccessControl contracts are NOT enumerable (no getRoleMember), so role
holders can't be listed via RPC; those we can only flag, not resolve.

For each sampled UUPS proxy we probe (calls go to the PROXY address, which
delegatecalls into the implementation, so role/owner state is the proxy's):
  owner(), UPGRADER_ROLE(), getRoleMemberCount(DEFAULT_ADMIN_ROLE),
  getRoleMemberCount(UPGRADER_ROLE), getRoleMember(...,0) for each.

Outputs a summary so we can choose the resolution strategy.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from collect.rpc_client import RPCClient, slot_to_address  # noqa: E402

PROC = ROOT / "data" / "processed"

OWNER = "0x8da5cb5b"
UPGRADER_ROLE_GETTER = "0xf72c0d8b"          # UPGRADER_ROLE()
GET_ROLE_MEMBER_COUNT = "0xca15c873"         # getRoleMemberCount(bytes32)
GET_ROLE_MEMBER = "0x9010d07c"               # getRoleMember(bytes32,uint256)
DEFAULT_ADMIN_ROLE = "0x" + "00" * 32
UPGRADER_ROLE_HASH = "0x189ab7a9244df0848122154315af71fe140f3db0fe014031783b0946b8c9d2e3"


def _enc_b32(hexval: str) -> str:
    return hexval[2:].rjust(64, "0")


def _enc_uint(n: int) -> str:
    return format(n, "064x")


def _decode_uint(raw):
    if not raw or raw == "0x":
        return None
    try:
        return int(raw, 16)
    except Exception:
        return None


def diagnose(rpc, addr):
    out = {"proxy_address": addr}
    # Ownable
    out["owner"] = slot_to_address(rpc.try_call(addr, OWNER) or "") if rpc.try_call(addr, OWNER) else None
    # AccessControl enumerable?
    dac = rpc.try_call(addr, GET_ROLE_MEMBER_COUNT + _enc_b32(DEFAULT_ADMIN_ROLE))
    out["default_admin_count"] = _decode_uint(dac)
    # UPGRADER_ROLE() defined?
    ur = rpc.try_call(addr, UPGRADER_ROLE_GETTER)
    out["has_upgrader_role_getter"] = bool(ur and ur != "0x")
    # try counts on UPGRADER_ROLE hash
    urc = rpc.try_call(addr, GET_ROLE_MEMBER_COUNT + _enc_b32(UPGRADER_ROLE_HASH))
    out["upgrader_role_count"] = _decode_uint(urc)
    # first member of each role, if any
    if out["default_admin_count"]:
        m = rpc.try_call(addr, GET_ROLE_MEMBER + _enc_b32(DEFAULT_ADMIN_ROLE) + _enc_uint(0))
        out["default_admin_member0"] = slot_to_address(m or "") if m else None
    if out["upgrader_role_count"]:
        m = rpc.try_call(addr, GET_ROLE_MEMBER + _enc_b32(UPGRADER_ROLE_HASH) + _enc_uint(0))
        out["upgrader_member0"] = slot_to_address(m or "") if m else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", type=int, default=300)
    args = ap.parse_args()

    prox = pd.read_parquet(PROC / "proxies.parquet")
    uups = prox[prox["proxy_type"] == "UUPS"].copy()
    # sample by activity if available
    act = PROC / "activity.parquet"
    if act.exists():
        a = pd.read_parquet(act)[["contract_address", "tx_count"]]
        a["contract_address"] = a["contract_address"].str.lower()
        uups["proxy_address"] = uups["proxy_address"].str.lower()
        uups = uups.merge(a, left_on="proxy_address", right_on="contract_address", how="left")
        uups = uups.sort_values("tx_count", ascending=False, na_position="last")
    sample = uups.head(args.sample)
    print(f"Diagnosing {len(sample)} UUPS proxies (by activity)")

    rpc = RPCClient()
    rows = []
    t0 = time.time()
    for i, (_, r) in enumerate(sample.iterrows(), 1):
        rows.append(diagnose(rpc, r["proxy_address"]))
        if i % 50 == 0:
            print(f"  {i}/{len(sample)} ({i/(time.time()-t0):.1f}/s)")

    df = pd.DataFrame(rows)
    has_owner = df["owner"].notna() & (df["owner"] != "0x0000000000000000000000000000000000000000")
    has_dac = df["default_admin_count"].fillna(0) > 0
    has_ur = df["upgrader_role_count"].fillna(0) > 0
    print("\n=== UUPS authorization pattern (sample) ===")
    print(f"  owner() present:                {has_owner.sum()}/{len(df)} ({has_owner.mean()*100:.1f}%)")
    print(f"  AccessControl enumerable (DEFAULT_ADMIN_ROLE count>0): {has_dac.sum()}/{len(df)} ({has_dac.mean()*100:.1f}%)")
    print(f"  UPGRADER_ROLE has members:      {has_ur.sum()}/{len(df)} ({has_ur.mean()*100:.1f}%)")
    print(f"  owner only (no AccessControl):  {(has_owner & ~has_dac).sum()}")
    print(f"  AccessControl only (no owner):  {(~has_owner & has_dac).sum()}")
    print(f"  both owner and AccessControl:   {(has_owner & has_dac).sum()}")
    print(f"  neither (opaque auth):          {(~has_owner & ~has_dac).sum()}")

    out = ROOT / "data" / "interim" / "uups_auth_sample.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
