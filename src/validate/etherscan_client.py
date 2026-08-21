"""
Etherscan API V2 client for independent proxy verification.

Used in validation: Etherscan independently analyzes whether a contract is a
proxy and (if so) its implementation. We compare that against our detector to
compute agreement — an objective, reproducible cross-check that does not depend
on human judgment.

API: getsourcecode returns fields including:
  - Proxy: "1" if Etherscan classifies it as a proxy, else "0"
  - Implementation: implementation address (if proxy)
  - ContractName, CompilerVersion, etc.

Rate limit: free tier ~5 calls/sec. We cache every response to disk so a
re-run never re-queries, and sleep between calls.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / "data" / "raw" / "etherscan"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Etherscan API V2 unified endpoint (chainid selects network)
BASE = "https://api.etherscan.io/v2/api"
CHAIN_ID = int(os.environ.get("CHAIN_ID", "1"))


class EtherscanClient:
    def __init__(self, api_key: str | None = None, delay: float = 0.25):
        self.api_key = api_key or os.environ.get("ETHERSCAN_API_KEY", "")
        if not self.api_key:
            raise SystemExit("Set ETHERSCAN_API_KEY in environment/.env")
        self.delay = delay

    def _cache_path(self, address: str) -> Path:
        return CACHE_DIR / f"{address.lower()}_source.json"

    def get_source(self, address: str) -> dict:
        """Return Etherscan getsourcecode result[0] dict (cached)."""
        cp = self._cache_path(address)
        if cp.exists():
            return json.loads(cp.read_text())

        params = {
            "chainid": CHAIN_ID,
            "module": "contract",
            "action": "getsourcecode",
            "address": address,
            "apikey": self.api_key,
        }
        for attempt in range(4):
            try:
                r = requests.get(BASE, params=params, timeout=20)
                r.raise_for_status()
                data = r.json()
                if data.get("status") == "1" and data.get("result"):
                    result = data["result"][0]
                elif "result" in data and isinstance(data["result"], list) and data["result"]:
                    result = data["result"][0]
                else:
                    # rate limit or NOTOK — back off and retry
                    time.sleep(1.0 * (attempt + 1))
                    continue
                cp.write_text(json.dumps(result, indent=2))
                time.sleep(self.delay)
                return result
            except requests.RequestException:
                time.sleep(1.0 * (attempt + 1))
        # give up: cache an empty marker so we don't loop forever
        empty = {"Proxy": "", "Implementation": "", "ContractName": "", "_error": "fetch_failed"}
        cp.write_text(json.dumps(empty))
        return empty

    @staticmethod
    def is_proxy(result: dict) -> bool | None:
        # Etherscan can only classify proxy status for VERIFIED source. For
        # unverified contracts it returns Proxy="0", which must NOT be read as
        # "not a proxy" — it means "cannot judge". Return None in that case so
        # these are excluded from the agreement denominator.
        verified = bool(result.get("SourceCode", "").strip())
        p = result.get("Proxy", "")
        if not verified:
            return None
        if p == "1":
            return True
        if p == "0":
            return False
        return None  # unknown

    @staticmethod
    def implementation(result: dict) -> str | None:
        impl = result.get("Implementation", "")
        if impl and impl != "0x0000000000000000000000000000000000000000" and len(impl) == 42:
            return impl.lower()
        return None

    @staticmethod
    def verified(result: dict) -> bool:
        # SourceCode non-empty => verified source available
        return bool(result.get("SourceCode", "").strip())


if __name__ == "__main__":
    import sys
    c = EtherscanClient()
    addr = sys.argv[1] if len(sys.argv) > 1 else "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
    res = c.get_source(addr)
    print(f"address: {addr}")
    print(f"  ContractName: {res.get('ContractName')}")
    print(f"  Etherscan Proxy: {res.get('Proxy')} -> is_proxy={c.is_proxy(res)}")
    print(f"  Implementation: {c.implementation(res)}")
    print(f"  verified source: {c.verified(res)}")
