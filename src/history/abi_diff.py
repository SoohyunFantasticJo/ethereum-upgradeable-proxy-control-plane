"""
MIS components from upgrade lineage via ABI diff.

For proxies upgraded >= 2 times, the lineage records successive implementation
addresses. We compare consecutive implementations to detect risky upgrades:

  - interface_break: an externally-callable function present in the OLD impl is
    ABSENT in the NEW impl (its selector disappeared). Callers relying on it
    break. We compute per-proxy the fraction of transitions that broke the
    interface; interface_break = 1 if ANY transition broke it, else 0.
    (Binary per spec: interface_break is a risk flag.)

  - unverified_new_impl: a new implementation in the lineage has NO verified
    source on Etherscan. Upgrading to an unverified contract is a transparency
    risk. = 1 if ANY post-deployment new impl is unverified, else 0.

  - storage_risk: NOT reliably computable from ABI alone (needs storage layout
    from source/compiler). Left as NaN — we do not guess.

We only process proxies with upgrade_count >= 2 (a single Upgraded event is the
initial implementation set, not a true upgrade-in-place). Function selectors are
read from each implementation's ABI (verified) to compare interfaces.

Output: data/processed/mis_components.parquet with per-proxy
  interface_break, unverified_new_impl, n_transitions, n_unverified_impls
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd
from eth_utils import keccak

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from validate.etherscan_client import EtherscanClient  # noqa: E402
from history.privilege_domains import get_abi  # reuse cached ABI fetch  # noqa: E402

PROC = ROOT / "data" / "processed"


def selectors_from_abi(abi: list) -> set[str]:
    """Set of 4-byte function selectors for externally-callable functions."""
    sels = set()
    for item in abi or []:
        if item.get("type") != "function":
            continue
        # build canonical signature: name(type1,type2,...)
        name = item.get("name", "")
        inputs = item.get("inputs", [])
        types = ",".join(_canonical_type(i) for i in inputs)
        sig = f"{name}({types})"
        sels.add("0x" + keccak(text=sig)[:4].hex())
    return sels


def _canonical_type(inp: dict) -> str:
    t = inp.get("type", "")
    if t.startswith("tuple"):
        comps = inp.get("components", [])
        inner = ",".join(_canonical_type(c) for c in comps)
        return f"({inner}){t[5:]}"  # tuple[] -> ()[]
    return t


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    upg = pd.read_parquet(PROC / "upgrades.parquet")
    upg["proxy_address"] = upg["proxy_address"].str.lower()
    multi = upg[upg["upgrade_count"] >= 2].copy()
    # restrict to proxies in our analyzed set (have controllers), to bound work
    ctrl = pd.read_parquet(PROC / "controllers.parquet")
    ctrl["proxy_address"] = ctrl["proxy_address"].str.lower()
    multi = multi[multi["proxy_address"].isin(set(ctrl["proxy_address"]))]
    if args.limit:
        multi = multi.head(args.limit)
    print(f"Proxies with >=2 upgrades (in analyzed set): {len(multi):,}")

    client = EtherscanClient()
    cache = ROOT / "data" / "interim" / "mis" / "abidiff_cache.jsonl"
    cache.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if cache.exists():
        for line in open(cache):
            try:
                done.add(json.loads(line)["proxy_address"])
            except Exception:
                pass
    todo = multi[~multi["proxy_address"].isin(done)]
    print(f"To process: {len(todo):,} (done {len(done):,})")

    t0 = time.time()
    with open(cache, "a") as cf:
        for i, (_, r) in enumerate(todo.iterrows(), 1):
            lineage = r["lineage"]
            impls = []
            for step in lineage:
                ni = step.get("new_impl") if isinstance(step, dict) else None
                if ni and isinstance(ni, str) and len(ni) == 42:
                    impls.append(ni.lower())
            # dedupe consecutive repeats, keep order
            seq = []
            for a in impls:
                if not seq or seq[-1] != a:
                    seq.append(a)

            interface_break = 0
            n_transitions = 0
            n_unverified = 0
            prev_sels = None
            for impl in seq:
                abi = get_abi(client, impl)
                verified = abi is not None
                if not verified:
                    n_unverified += 1
                sels = selectors_from_abi(abi) if abi else set()
                if prev_sels is not None and prev_sels:
                    n_transitions += 1
                    # functions removed in the new impl
                    removed = prev_sels - sels
                    if removed and sels:  # sels empty => unverified, can't judge
                        interface_break = 1
                prev_sels = sels if sels else prev_sels

            rec = {
                "proxy_address": r["proxy_address"],
                "n_impls": len(seq),
                "n_transitions": n_transitions,
                "interface_break": float(interface_break) if n_transitions > 0 else None,
                "unverified_new_impl": 1.0 if n_unverified > 0 else 0.0,
                "n_unverified_impls": n_unverified,
            }
            cf.write(json.dumps(rec) + "\n")
            cf.flush()
            if i % 25 == 0 or i == len(todo):
                rate = i / (time.time() - t0)
                eta = (len(todo) - i) / rate if rate else 0
                print(f"  {i:,}/{len(todo):,} ({rate:.1f}/s, ETA {eta/60:.1f}m)")

    rows = [json.loads(l) for l in open(cache)]
    df = pd.DataFrame(rows)
    df.to_parquet(PROC / "mis_components.parquet", index=False)
    print(f"\nWrote {len(df):,} -> mis_components.parquet")
    jb = df[df["interface_break"].notna()]
    print(f"\ninterface_break judgable: {len(jb):,}")
    if len(jb):
        print(f"  interface broke in >=1 transition: {int(jb['interface_break'].sum()):,} "
              f"({jb['interface_break'].mean()*100:.1f}%)")
    print(f"unverified_new_impl=1: {int(df['unverified_new_impl'].sum()):,} "
          f"({df['unverified_new_impl'].mean()*100:.1f}%)")


if __name__ == "__main__":
    main()
