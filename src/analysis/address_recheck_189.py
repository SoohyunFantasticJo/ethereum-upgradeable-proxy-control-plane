"""Recollect the 189-record operational-owner/controller address comparison.

The script independently queries the proxy-context operational owner and the
proxy-type-specific upgrade controller at the frozen snapshot block recorded in
``data/controller_owner_address_comparison_189.csv``. It does not use the
previously stored owner/controller addresses to form the new verdict.

External requirement: an archive-capable Ethereum JSON-RPC endpoint supplied by
``--rpc-url`` or the ``ETH_RPC_URL`` environment variable.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests

OWNER_SELECTOR = "0x8da5cb5b"
ADMIN_SLOT = "0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103"
BEACON_SLOT = "0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50"

DEFAULT_INPUT = Path("data/controller_owner_address_comparison_189.csv")
DEFAULT_SOURCE_DIR = Path("data/gating_source_subset/source")
DEFAULT_OUTPUT = Path("generated/controller_owner_address_comparison_189_recollected.csv")
DEFAULT_EVIDENCE_DIR = Path("generated/rpc_evidence/address_recheck_189")


def to_address(value: str | None) -> str | None:
    if not value or value == "0x" or len(value) < 42:
        return None
    address = "0x" + value[-40:]
    return None if address == "0x" + "0" * 40 else address.lower()


class RpcClient:
    def __init__(self, url: str):
        self.url = url
        self.counter = 0

    def call(self, method: str, params: list[Any]) -> dict[str, Any]:
        self.counter += 1
        try:
            response = requests.post(
                self.url,
                json={"jsonrpc": "2.0", "id": self.counter, "method": method, "params": params},
                timeout=20,
            )
            response.raise_for_status()
            return response.json()
        except Exception as exc:  # Collection errors are preserved as evidence.
            return {"error": str(exc)}


class SourceRepository:
    def __init__(self, root: Path):
        self.root = root
        self.cache: dict[str, str] = {}

    def load(self, implementation: str) -> str:
        key = str(implementation).lower()
        if key not in self.cache:
            path = self.root / f"{key}_source.json"
            source = ""
            if path.exists():
                try:
                    source = json.loads(path.read_text(encoding="utf-8")).get("SourceCode", "") or ""
                except (OSError, json.JSONDecodeError, AttributeError):
                    source = ""
            self.cache[key] = source
        return self.cache[key]


def uups_authorization_kind(source: str) -> str:
    """Return ONLY_OWNER, ROLE_OR_CUSTOM, NOT_FOUND, or SOURCE_UNAVAILABLE."""

    if not source:
        return "SOURCE_UNAVAILABLE"
    implementations: list[tuple[str, str]] = []
    for match in re.finditer(r"function\s+_authorizeUpgrade\s*\(", source):
        brace = source.find("{", match.end())
        semicolon = source.find(";", match.end())
        if semicolon != -1 and (brace == -1 or semicolon < brace):
            continue
        if brace == -1:
            continue
        signature = source[match.start() : brace]
        depth = 0
        cursor = brace
        while cursor < len(source) and cursor < brace + 2000:
            if source[cursor] == "{":
                depth += 1
            elif source[cursor] == "}":
                depth -= 1
                if depth == 0:
                    break
            cursor += 1
        implementations.append((signature, source[brace : cursor + 1]))
    if not implementations:
        return "NOT_FOUND"
    implementations.sort(key=lambda item: len(item[1].strip()), reverse=True)
    signature, body = implementations[0]
    if re.search(r"\bonlyOwner\b", signature):
        return "ONLY_OWNER"
    if re.search(r"onlyRole|hasRole|_checkRole", signature + " " + body):
        return "ROLE_OR_CUSTOM"
    return "ROLE_OR_CUSTOM"


def eth_call(client: RpcClient, address: str, data: str, block: str) -> tuple[str | None, dict[str, Any]]:
    response = client.call("eth_call", [{"to": address, "data": data}, block])
    return response.get("result"), response


def recollect_record(
    record: Any,
    client: RpcClient,
    sources: SourceRepository,
    evidence_dir: Path,
) -> dict[str, Any]:
    block_number = int(record.snapshot_block)
    block = hex(block_number)
    requests_log: list[dict[str, Any]] = []
    responses_log: list[dict[str, Any]] = []

    def call(method: str, params: list[Any], label: str) -> str | None:
        requests_log.append({"method": method, "params": params, "label": label})
        response = client.call(method, params)
        responses_log.append({"label": label, "response": response})
        time.sleep(0.05)
        return response.get("result")

    operational_owner = to_address(
        call("eth_call", [{"to": record.proxy_address, "data": OWNER_SELECTOR}, block], "operational_owner")
    )

    controller: str | None = None
    path: list[str] = []
    status = ""
    authorization_check: str | None = None

    if record.proxy_type == "Transparent":
        admin = to_address(call("eth_getStorageAt", [record.proxy_address, ADMIN_SLOT, block], "admin_slot"))
        if admin:
            path.append(f"admin:{admin}")
            code = call("eth_getCode", [admin, block], "admin_code")
            if code and code != "0x":
                owner = to_address(call("eth_call", [{"to": admin, "data": OWNER_SELECTOR}, block], "proxyadmin_owner"))
                if owner:
                    path.append(f"owner:{owner}")
                    controller, status = owner, "ok_via_proxyadmin"
                else:
                    controller, status = admin, "ok_admin_no_owner"
            else:
                controller, status = admin, "ok_eoa_admin"
        else:
            status = "no_admin_slot"

    elif record.proxy_type == "Beacon":
        beacon = to_address(call("eth_getStorageAt", [record.proxy_address, BEACON_SLOT, block], "beacon_slot"))
        if beacon:
            path.append(f"beacon:{beacon}")
            owner = to_address(call("eth_call", [{"to": beacon, "data": OWNER_SELECTOR}, block], "beacon_owner"))
            if owner:
                path.append(f"owner:{owner}")
                controller, status = owner, "ok"
            else:
                status = "beacon_no_owner"
        else:
            status = "no_beacon_slot"

    elif record.proxy_type == "UUPS":
        authorization_check = uups_authorization_kind(sources.load(record.impl))
        if authorization_check == "ONLY_OWNER":
            controller = operational_owner
            path.append(f"owner:{operational_owner}")
            status = "ok_uups_onlyowner"
        else:
            status = f"uups_not_owner_authorized:{authorization_check.lower()}"
    else:
        status = "unsupported_type"

    if controller is None and status.startswith("uups_not_owner"):
        verdict = "NOT_OWNER_AUTHORIZED_UUPS"
    elif controller is None:
        verdict = "UPGRADE_CONTROLLER_UNRESOLVED"
    elif operational_owner is None:
        verdict = "OPERATIONAL_OWNER_UNRESOLVED"
    elif operational_owner == controller:
        verdict = "SAME_ADDRESS"
    else:
        verdict = "DIFFERENT_ADDRESS"

    record_dir = evidence_dir / record.impl_id
    record_dir.mkdir(parents=True, exist_ok=True)
    (record_dir / "rpc_requests.json").write_text(json.dumps(requests_log, indent=2), encoding="utf-8")
    (record_dir / "rpc_responses.json").write_text(json.dumps(responses_log, indent=2), encoding="utf-8")

    return {
        "impl_id": record.impl_id,
        "proxy_address": record.proxy_address,
        "impl": record.impl,
        "proxy_type": record.proxy_type,
        "domain": record.domain,
        "function": record.function,
        "snapshot_block": block_number,
        "operational_owner": operational_owner,
        "upgrade_controller": controller,
        "resolution_path": " -> ".join(path),
        "resolution_status": status,
        "uups_authorize_check": authorization_check,
        "address_verdict": verdict,
        "prior_pipeline_match": record.prior_pipeline_match,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Recollect the 189-record address comparison at its frozen block.")
    parser.add_argument("--rpc-url", default=os.environ.get("ETH_RPC_URL"))
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--evidence-dir", type=Path, default=DEFAULT_EVIDENCE_DIR)
    args = parser.parse_args()
    if not args.rpc_url:
        parser.error("Provide --rpc-url or set ETH_RPC_URL.")

    input_table = pd.read_csv(args.input)
    client = RpcClient(args.rpc_url)
    sources = SourceRepository(args.source_dir)
    rows = [
        recollect_record(record, client, sources, args.evidence_dir)
        for record in input_table.itertuples(index=False)
    ]
    result = pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False)
    print(f"Recollected records: {len(result):,}")
    print(result["address_verdict"].value_counts().to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
