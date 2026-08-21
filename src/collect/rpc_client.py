"""
RPC client for EIP-1967 proxy detection.

Provides thin wrappers over JSON-RPC methods needed for proxy detection:
  - eth_getCode      : distinguish EOA vs contract
  - eth_getStorageAt : read EIP-1967 implementation/admin/beacon slots

Design notes:
  - All raw responses are cached to data/raw/rpc/ as JSON so we never
    re-hit the endpoint for the same (address, slot) pair. This matters
    for public endpoints with tight rate limits.
  - Retries with exponential backoff via a simple loop (no tenacity dep yet).
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests
from eth_utils import to_checksum_address

# Repo root = two levels up from this file (src/collect/rpc_client.py)
ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / "data" / "raw" / "rpc"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_RPC = os.environ.get("ETH_RPC_URL", "https://ethereum-rpc.publicnode.com")

ZERO_ADDR = "0x0000000000000000000000000000000000000000"


class RPCError(Exception):
    pass


class RPCRevert(Exception):
    """JSON-RPC returned an error result (e.g. execution reverted, no such
    function). This is a definitive answer, not a transient failure, so it
    must NOT be retried."""
    pass


class RPCClient:
    def __init__(self, url: str | None = None, max_retries: int = 4, timeout: int = 20):
        self.url = url or DEFAULT_RPC
        self.max_retries = max_retries
        self.timeout = timeout
        self._id = 0

    def _call(self, method: str, params: list):
        """Single JSON-RPC call. Retries transient network errors with backoff.
        A JSON-RPC error result (revert / missing function) raises RPCRevert
        immediately without retry — it is a definitive answer."""
        self._id += 1
        payload = {"jsonrpc": "2.0", "id": self._id, "method": method, "params": params}
        last_err = None
        for attempt in range(self.max_retries):
            try:
                r = requests.post(self.url, json=payload, timeout=self.timeout)
                r.raise_for_status()
                data = r.json()
                if "error" in data:
                    # definitive: revert, invalid opcode, no such function, etc.
                    raise RPCRevert(f"{method} -> {data['error']}")
                return data["result"]
            except RPCRevert:
                raise  # do not retry
            except (requests.RequestException, ValueError) as e:
                last_err = e
                time.sleep(0.5 * (2 ** attempt))
        raise RPCError(f"{method} failed after {self.max_retries} attempts: {last_err}")

    # --- public methods ---

    def get_code(self, address: str) -> str:
        """Return bytecode hex. '0x' (or empty) means EOA / no contract."""
        addr = to_checksum_address(address)
        return self._call("eth_getCode", [addr, "latest"])

    def is_contract(self, address: str) -> bool:
        code = self.get_code(address)
        return code not in ("0x", "0x0", "", None)

    def get_storage_at(self, address: str, slot: str) -> str:
        """Read a 32-byte storage slot. Returns 0x-prefixed 32-byte hex."""
        addr = to_checksum_address(address)
        return self._call("eth_getStorageAt", [addr, slot, "latest"])

    def eth_call(self, to: str, data: str) -> str:
        """Low-level eth_call. `data` is 0x-prefixed calldata (selector+args).
        Returns 0x-prefixed return data, or raises RPCError on revert."""
        addr = to_checksum_address(to)
        return self._call("eth_call", [{"to": addr, "data": data}, "latest"])

    def try_call(self, to: str, data: str):
        """eth_call that returns None instead of raising (function may not exist).
        Reverts return None immediately (no retry); network errors still retry
        inside _call before surfacing as RPCError, also caught here."""
        try:
            result = self.eth_call(to, data)
            if result in ("0x", "", None):
                return None
            return result
        except (RPCRevert, RPCError):
            return None


def slot_to_address(slot_value: str) -> str | None:
    """
    EIP-1967 stores an address right-aligned in a 32-byte slot.
    Extract the low 20 bytes; return checksummed address, or None if empty/zero.
    """
    if slot_value is None:
        return None
    raw = slot_value[2:] if slot_value.startswith("0x") else slot_value
    raw = raw.rjust(64, "0")
    addr_hex = "0x" + raw[-40:]
    if int(addr_hex, 16) == 0:
        return None
    return to_checksum_address(addr_hex)


def _cache_path(address: str) -> Path:
    return CACHE_DIR / f"{address.lower()}.json"


def read_cached(address: str) -> dict | None:
    p = _cache_path(address)
    if p.exists():
        return json.loads(p.read_text())
    return None


def write_cached(address: str, record: dict) -> None:
    _cache_path(address).write_text(json.dumps(record, indent=2))


if __name__ == "__main__":
    # quick connectivity smoke test
    import sys

    rpc = RPCClient()
    print(f"RPC endpoint: {rpc.url}")
    test_addr = sys.argv[1] if len(sys.argv) > 1 else "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"  # USDC proxy
    print(f"Testing address: {test_addr}")
    print(f"  is_contract: {rpc.is_contract(test_addr)}")
    impl_slot = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
    raw = rpc.get_storage_at(test_addr, impl_slot)
    print(f"  impl slot raw: {raw}")
    print(f"  impl address : {slot_to_address(raw)}")
