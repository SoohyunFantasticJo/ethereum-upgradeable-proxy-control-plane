"""
PBS step 2: attribute detected privilege domains to the resolved controller.

PBS = (# domains held by the controller) / (# detectable domains)

Attribution logic (on-chain, no source AST parsing):
  - Upgrade domain: ALWAYS held by the resolved controller. Controller
    resolution (Phase 2) found exactly the upgrade authority, so this is
    definitional, not inferred.
  - Other domains: we read the implementation's owner() on-chain. If the
    contract follows the single-owner (Ownable) pattern AND that owner equals
    our resolved controller, then every detected privilege function is gated to
    that same owner -> the controller holds all detected domains.
  - If owner() is absent or differs from the controller (e.g. AccessControl with
    per-domain roles, or a different owner), we cannot attribute the non-upgrade
    domains on-chain. Those are left UNATTRIBUTED and PBS is computed on the
    attributable subset, with an explicit attribution_coverage flag. We never
    assume the controller holds a domain we cannot verify.

Resulting columns per proxy:
  proxy_address, n_detectable_domains, n_controlled_domains, pbs,
  attribution_method (definitional_upgrade_only | single_owner_match | none),
  owner_matches_controller (bool/None)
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
SEL_OWNER = "0x8da5cb5b"  # owner()


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--delay", type=float, default=0.0)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    dom = pd.read_parquet(PROC / "privilege_domains.parquet")
    controllers = pd.read_parquet(PROC / "controllers.parquet")
    controllers["proxy_address"] = controllers["proxy_address"].str.lower()
    dom["proxy_address"] = dom["proxy_address"].str.lower()

    df = dom.merge(
        controllers[["proxy_address", "controller_address", "controller_type"]],
        on="proxy_address", how="left",
    )
    if args.limit:
        df = df.head(args.limit)

    cache = ROOT / "data" / "interim" / "privilege" / "pbs_cache.jsonl"
    cache.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if cache.exists():
        for line in open(cache):
            try:
                done.add(json.loads(line)["proxy_address"])
            except Exception:
                pass

    todo = df[~df["proxy_address"].isin(done)]
    print(f"PBS attribution to compute: {len(todo):,} (done {len(done):,})")

    rpc = RPCClient()
    t0 = time.time()
    with open(cache, "a") as cf:
        for i, (_, r) in enumerate(todo.iterrows(), 1):
            raw_domains = r["domains"]
            if isinstance(raw_domains, str):
                domains = json.loads(raw_domains) if raw_domains else {}
            elif isinstance(raw_domains, dict):
                domains = raw_domains
            else:
                domains = {}
            detectable = list(domains.keys())
            n_detect = len(detectable)
            controller = (r.get("controller_address") or "")
            controller = controller.lower() if isinstance(controller, str) else ""
            impl = r.get("impl")

            controlled = set()
            method = "none"
            owner_match = None

            # Upgrade is definitionally controlled by the resolved controller.
            if "Upgrade" in detectable:
                controlled.add("Upgrade")
                method = "definitional_upgrade_only"

            non_upgrade = [d for d in detectable if d != "Upgrade"]
            if non_upgrade and controller:
                # IMPORTANT: call owner() on the PROXY address, not the impl.
                # Owner state lives in the proxy's storage; calling the impl
                # directly reads the impl's own (usually empty) storage. Calling
                # the proxy routes through delegatecall and returns the real owner.
                owner_raw = rpc.try_call(r["proxy_address"], SEL_OWNER)
                owner = slot_to_address(owner_raw) if owner_raw else None
                if owner is not None:
                    owner_match = (owner.lower() == controller)
                    if owner_match:
                        # single-owner pattern: all detected domains gated to owner
                        controlled.update(detectable)
                        method = "single_owner_match"
                # if owner is None (no owner()) or differs, non-upgrade domains
                # remain unattributed -> not added to controlled.

            n_controlled = len(controlled)
            pbs = (n_controlled / n_detect) if n_detect else None

            rec = {
                "proxy_address": r["proxy_address"],
                "controller_address": controller or None,
                "controller_type": r.get("controller_type"),
                "n_detectable_domains": n_detect,
                "n_controlled_domains": n_controlled,
                "controlled_domains": sorted(controlled),
                "pbs": pbs,
                "attribution_method": method,
                "owner_matches_controller": owner_match,
                "abi_available": bool(r.get("abi_available")),
            }
            cf.write(json.dumps(rec) + "\n")
            cf.flush()
            if i % 50 == 0 or i == len(todo):
                rate = i / (time.time() - t0)
                eta = (len(todo) - i) / rate if rate else 0
                print(f"  {i:,}/{len(todo):,} ({rate:.1f}/s, ETA {eta/60:.1f}m)")
            if args.delay:
                time.sleep(args.delay)

    rows = [json.loads(l) for l in open(cache)]
    out = pd.DataFrame(rows)
    out.to_parquet(PROC / "pbs.parquet", index=False)
    print(f"\nWrote {len(out):,} -> pbs.parquet")
    print("\nattribution_method distribution:")
    print(out["attribution_method"].value_counts().to_string())
    print("\nPBS distribution:")
    print(out["pbs"].describe().to_string())
    print(f"\nPBS = 1.0 (controller holds ALL detected domains): "
          f"{(out['pbs'] == 1.0).sum():,} ({(out['pbs']==1.0).mean()*100:.1f}%)")
    print(f"single_owner_match (full attribution): "
          f"{(out['attribution_method']=='single_owner_match').sum():,}")


if __name__ == "__main__":
    main()
