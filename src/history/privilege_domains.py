"""
Privilege-domain extraction for PBS (Privilege Breadth Score).

PBS = (# domains the controller actually controls) / (# detectable domains)

This module does the DETECTION half: for each proxy's implementation, fetch the
ABI (Etherscan, verified only) and classify externally-callable, state-mutating
functions into the 8 privilege domains from the research plan. A domain is
"detectable" for a contract if at least one function maps to it.

We deliberately do NOT infer access control here (whether the function is gated
to our controller). That is a separate, harder step; the spec says to keep the
denominator to *detectable* domains and not to guess. So this module produces,
per proxy:
  - which of the 8 domains are present (detectable)
  - the matching function names (for audit)
Access-control attribution (same_controller_*) is layered on afterwards where
source analysis permits; until then PBS uses domain presence as detectable set
and we flag attribution coverage honestly.

Domain matching is by function-NAME regex on the ABI (not raw 4-byte selectors),
which avoids selector collisions and catches naming variants (mint/mintTo/_mint).
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from validate.etherscan_client import EtherscanClient  # noqa: E402

ABI_CACHE = ROOT / "data" / "raw" / "etherscan_abi"
ABI_CACHE.mkdir(parents=True, exist_ok=True)
OUT_DIR = ROOT / "data" / "processed"

# Domain -> list of regex patterns matched against function names (case-insensitive).
# Patterns are intentionally conservative; over-broad patterns inflate PBS.
DOMAIN_PATTERNS = {
    "Upgrade": [r"^upgradeto", r"^_authorizeupgrade", r"^setimplementation", r"^upgrade$"],
    "Pause": [r"^pause$", r"^unpause$", r"^setpaused", r"^freeze", r"^emergencystop"],
    "Mint_Burn": [r"mint", r"burn"],
    "Treasury": [r"^withdraw", r"^sweep", r"^rescue", r"transferfunds", r"^claimfees?", r"^collect"],
    "Oracle": [r"oracle", r"pricefeed", r"aggregator", r"^updateprice", r"^setprice"],
    "Fee_Parameter": [r"^setfee", r"^setparameter", r"^setconfig", r"^setrate", r"^settreasury", r"^setparams?"],
    "Bridge_Message": [r"bridge", r"relaymessage", r"sendmessage", r"processmessage", r"crosschain"],
    "Ownership_Role": [r"^transferownership", r"^grantrole", r"^revokerole", r"^setadmin", r"^renounceownership", r"^setowner"],
}

# function names that look privileged but are read-only or user-facing; exclude.
EXCLUDE_IF_VIEW = True  # rely on ABI stateMutability


def classify_function(name: str) -> list[str]:
    """Return list of domains a function name maps to (can be >1, rarely)."""
    n = name.lower()
    hits = []
    for domain, pats in DOMAIN_PATTERNS.items():
        if any(re.search(p, n) for p in pats):
            hits.append(domain)
    return hits


def domains_for_abi(abi: list, is_proxy: bool = False) -> dict:
    """Given a parsed ABI, return {domain: [func_names]} for mutating functions.

    If is_proxy is True, the Upgrade domain is always present: a proxy is by
    definition upgradeable, and the upgrade authority is exactly the controller
    we resolved in Phase 2. For Transparent/Beacon proxies the upgrade function
    lives on the proxy/admin (not the implementation ABI we inspect here), so we
    must not rely on finding it in the ABI."""
    found = {}
    for item in abi:
        if item.get("type") != "function":
            continue
        if EXCLUDE_IF_VIEW and item.get("stateMutability") in ("view", "pure"):
            continue
        name = item.get("name", "")
        for d in classify_function(name):
            found.setdefault(d, [])
            if name not in found[d]:
                found[d].append(name)
    if is_proxy:
        found.setdefault("Upgrade", [])
        if "__proxy_upgrade__" not in found["Upgrade"]:
            found["Upgrade"].append("__proxy_upgrade__")
    return found


def get_abi(client: EtherscanClient, address: str) -> list | None:
    """Fetch + cache ABI for an address. Returns parsed list or None."""
    cp = ABI_CACHE / f"{address.lower()}_abi.json"
    if cp.exists():
        txt = cp.read_text()
        try:
            return json.loads(txt) if txt.strip() and txt.strip() != "null" else None
        except json.JSONDecodeError:
            return None
    # reuse getsourcecode (already returns ABI) to save a call
    res = client.get_source(address)
    abi_str = res.get("ABI", "")
    if not abi_str or abi_str.startswith("Contract source code not verified"):
        cp.write_text("null")
        return None
    try:
        abi = json.loads(abi_str)
    except json.JSONDecodeError:
        cp.write_text("null")
        return None
    cp.write_text(json.dumps(abi))
    return abi


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    proxies = pd.read_parquet(OUT_DIR / "proxies.parquet")
    proxies["proxy_address"] = proxies["proxy_address"].str.lower()
    # only proxies with a known implementation we can inspect
    have_impl = proxies[proxies["implementation_address"].notna()].copy()
    have_impl["implementation_address"] = have_impl["implementation_address"].str.lower()

    # Process highest-activity proxies first: complete-case MCE concentrates in
    # verified (high-activity) proxies, so an interrupted run still yields the
    # most valuable rows. Join exposure if available and sort descending.
    act_path = OUT_DIR / "activity.parquet"
    if act_path.exists():
        act = pd.read_parquet(act_path)[["contract_address", "tx_count"]]
        act["contract_address"] = act["contract_address"].str.lower()
        have_impl = have_impl.merge(
            act.rename(columns={"contract_address": "proxy_address"}),
            on="proxy_address", how="left",
        )
        have_impl = have_impl.sort_values("tx_count", ascending=False, na_position="last")
    if args.limit:
        have_impl = have_impl.head(args.limit)
    print(f"Proxies with implementation: {len(have_impl):,}")

    client = EtherscanClient()
    cache = ROOT / "data" / "interim" / "privilege" / "domains_cache.jsonl"
    cache.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if cache.exists():
        for line in open(cache):
            try:
                done.add(json.loads(line)["proxy_address"])
            except Exception:
                pass

    todo = have_impl[~have_impl["proxy_address"].isin(done)]
    print(f"To process: {len(todo):,} (done {len(done):,})")

    t0 = time.time()
    with open(cache, "a") as cf:
        for i, (_, r) in enumerate(todo.iterrows(), 1):
            impl = r["implementation_address"]
            is_proxy = r["proxy_type"] in ("Transparent", "UUPS", "Beacon")
            abi = get_abi(client, impl)
            if abi is None:
                # ABI not available, but if it's a proxy we still KNOW the
                # upgrade domain exists and is held by the resolved controller.
                dom = {"Upgrade": ["__proxy_upgrade__"]} if is_proxy else {}
                rec = {"proxy_address": r["proxy_address"], "impl": impl,
                       "proxy_type": r["proxy_type"],
                       "abi_available": False, "domains": dom, "n_domains": len(dom)}
            else:
                dom = domains_for_abi(abi, is_proxy=is_proxy)
                rec = {"proxy_address": r["proxy_address"], "impl": impl,
                       "proxy_type": r["proxy_type"],
                       "abi_available": True, "domains": dom, "n_domains": len(dom)}
            cf.write(json.dumps(rec) + "\n")
            cf.flush()
            if i % 50 == 0 or i == len(todo):
                rate = i / (time.time() - t0)
                eta = (len(todo) - i) / rate if rate else 0
                print(f"  {i:,}/{len(todo):,} ({rate:.1f}/s, ETA {eta/60:.1f}m)")

    # consolidate. Store `domains` as a JSON STRING, not a dict: parquet would
    # otherwise coerce all rows to a shared struct schema, polluting each row
    # with every other row's domain keys (empty), inflating n_domains.
    rows = []
    for l in open(cache):
        r = json.loads(l)
        r["domains"] = json.dumps(r.get("domains", {}))
        rows.append(r)
    df = pd.DataFrame(rows)
    df.to_parquet(OUT_DIR / "privilege_domains.parquet", index=False)
    avail = df[df["abi_available"]]
    print(f"\nWrote {len(df):,} ({len(avail):,} with ABI)")
    if len(avail):
        print("\ndetectable-domain count distribution (ABI-available):")
        print(avail["n_domains"].value_counts().sort_index().to_string())
        from collections import Counter
        c = Counter()
        for d in avail["domains"]:
            for k in json.loads(d).keys():
                c[k] += 1
        print("\ndomain prevalence:")
        for k, v in c.most_common():
            print(f"  {k}: {v} ({v/len(avail)*100:.1f}%)")


if __name__ == "__main__":
    main()
