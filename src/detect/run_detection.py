"""
Run EIP-1967 proxy detection over a large candidate list with resume support.

Why a separate runner:
  The detector in proxy_slots.py handles one address. For thousands of
  addresses over a rate-limited public RPC we need:
    - incremental save (crash/rate-limit safe; re-running resumes)
    - progress reporting
    - a small inter-call delay to be polite to public endpoints

Output is appended to a JSONL cache (one record per address). A final step
consolidates the cache into proxies.parquet. Re-running skips addresses already
in the cache, so you can stop and resume freely.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from collect.rpc_client import RPCClient  # noqa: E402
from detect.proxy_slots import detect  # noqa: E402

CACHE = ROOT / "data" / "interim" / "proxy_detection" / "detection_cache.jsonl"
CACHE.parent.mkdir(parents=True, exist_ok=True)


def load_done() -> set[str]:
    done = set()
    if CACHE.exists():
        with open(CACHE) as f:
            for line in f:
                try:
                    done.add(json.loads(line)["proxy_address"].lower())
                except Exception:
                    pass
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(ROOT / "data" / "pilot_proxies.csv"))
    ap.add_argument("--output", default=str(ROOT / "data" / "processed" / "proxies.parquet"))
    ap.add_argument("--delay", type=float, default=0.05, help="seconds between addresses")
    ap.add_argument("--limit", type=int, default=None, help="process at most N new addresses")
    args = ap.parse_args()

    rpc = RPCClient()
    print(f"RPC endpoint: {rpc.url}")

    addrs = pd.read_csv(args.input)["address"].str.lower().tolist()
    done = load_done()
    todo = [a for a in addrs if a not in done]
    if args.limit:
        todo = todo[: args.limit]
    print(f"Total: {len(addrs):,} | already done: {len(done):,} | to process: {len(todo):,}\n")

    t0 = time.time()
    errors = 0
    with open(CACHE, "a") as cache:
        for i, addr in enumerate(todo, 1):
            try:
                rec = detect(rpc, addr)
                cache.write(json.dumps(asdict(rec)) + "\n")
                cache.flush()
            except Exception as e:
                errors += 1
                cache.write(json.dumps({"proxy_address": addr, "error": str(e)}) + "\n")
                cache.flush()
            if i % 50 == 0 or i == len(todo):
                rate = i / (time.time() - t0)
                eta = (len(todo) - i) / rate if rate else 0
                print(f"  {i:,}/{len(todo):,}  ({rate:.1f}/s, ETA {eta/60:.1f}m, errors {errors})")
            if args.delay:
                time.sleep(args.delay)

    # consolidate cache -> parquet
    rows = []
    with open(CACHE) as f:
        for line in f:
            r = json.loads(line)
            if "error" not in r:
                rows.append(r)
    df = pd.DataFrame(rows)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(args.output, index=False)
    print(f"\nConsolidated {len(df):,} detected -> {args.output}")
    print("\nproxy_type counts:")
    print(df["proxy_type"].value_counts().to_string())
    print("\ndetection_method counts:")
    print(df["detection_method"].value_counts().to_string())


if __name__ == "__main__":
    main()
