"""Run the published classifier and resolver entry points without a network connection."""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

import pandas as pd
import yaml


HERE = Path(__file__).resolve().parent
FILES = ("src/collect/rpc_client.py", "src/detect/run_detection.py",
         "src/detect/proxy_slots.py", "src/resolve/controller_resolver.py")
BLOCK = 25_290_492
TAG = hex(BLOCK)
PROXY = "0x" + "a" * 40
ADMIN = "0x" + "b" * 40


def main_entry(file, *args):
    with patch.object(sys, "argv", [str(file), *map(str, args)]), contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path(str(file), run_name="__main__")


def run(release, work):
    with ZipFile(release) as archive:
        for name in FILES:
            target = work / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(name))
        shipped_slots = json.loads(archive.read("config/storage_slots.json"))
    subprocess.run(["git", "apply", "--check", str(HERE / "fixed_block_collection.patch")],
                   cwd=work, check=True)
    subprocess.run(["git", "apply", str(HERE / "fixed_block_collection.patch")], cwd=work, check=True)
    (work / "config").mkdir()
    shutil.copy(HERE / "proxy_slots.yaml", work / "config/proxy_slots.yaml")
    slots = yaml.safe_load((HERE / "proxy_slots.yaml").read_text())["eip1967"]
    for name, value in slots.items():
        assert value == shipped_slots["eip1967.proxy." + name]
    (work / "data").mkdir()
    candidates = work / "data/pilot_proxies.csv"
    candidates.write_text("address\n" + PROXY + "\n")
    # The fixture defines an ordinary contract, three storage fields and empty interface replies.
    # The spy accepts read-only methods only and never opens a transport connection.
    captured = []
    def respond(url, *, json, timeout):
        method, params = json["method"], json["params"]
        captured.append((method, params[-1]))
        if method == "eth_getCode":
            result = "0x01"
        elif method == "eth_getStorageAt":
            values = {slots["admin"]: ADMIN, slots["implementation"]: PROXY}
            value = values.get(params[1], "0x0")
            result = "0x" + value[2:].zfill(64)
        elif method == "eth_call":
            result = "0x"
        else:
            raise AssertionError(f"Unexpected RPC method {method}")
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"result": result})

    transport = ModuleType("requests")
    transport.post = respond
    transport.RequestException = RuntimeError
    addresses = ModuleType("eth_utils")
    addresses.to_checksum_address = lambda value: value.lower()
    detector = work / "src/detect/run_detection.py"
    resolver = work / "src/resolve/controller_resolver.py"
    with patch.dict(sys.modules, {"requests": transport, "eth_utils": addresses}), \
         patch.dict(os.environ, {"SNAPSHOT_BLOCK": str(BLOCK), "ETH_RPC_URL": "http://offline.invalid"}), \
         patch.object(pd, "read_parquet", pd.read_csv), \
         patch.object(pd.DataFrame, "to_parquet", pd.DataFrame.to_csv):
        main_entry(detector, "--delay", 0)
        main_entry(resolver, "--delay", 0)
        methods = {method for method, tag in captured}
        assert methods == {"eth_getCode", "eth_getStorageAt", "eth_call"}
        assert all(tag == TAG for method, tag in captured)
        data = work / "data/snapshots" / TAG
        classified = pd.read_csv(data / "processed/proxies.parquet")
        resolved = pd.read_csv(data / "processed/controllers.parquet")
        assert len(classified) == len(resolved) == 1
        assert classified.loc[0, "snapshot_block"] == resolved.loc[0, "snapshot_block"] == TAG
        assert resolved.loc[0, "controller_address"] == ADMIN
        total_requests = len(captured)
        main_entry(detector, "--delay", 0)
        main_entry(resolver, "--delay", 0)
        assert len(captured) == total_requests, "same-block resume issued requests"
        for wrong in ("0x10", "mixed", None):
            df = classified.copy()
            if wrong is None:
                df = df.drop(columns=["snapshot_block"])
            elif wrong == "mixed":
                df = pd.concat([df, df.assign(snapshot_block=pd.NA)], ignore_index=True)
            else:
                df["snapshot_block"] = wrong
            df.to_csv(work / "wrong.csv", index=False)
            try:
                main_entry(resolver, "--input", work / "wrong.csv", "--delay", 0)
            except ValueError as exc:
                assert "snapshot block" in str(exc)
            else:
                raise AssertionError("resolver accepted unstamped or mismatched input")
        assert len(captured) == total_requests
        for key in ("collect.rpc_client", "detect.proxy_slots"):
            sys.modules.pop(key, None)
        os.environ["SNAPSHOT_BLOCK"] = hex(BLOCK + 1)
        main_entry(detector, "--delay", 0)
        main_entry(resolver, "--delay", 0)
        assert len(captured) == 2 * total_requests
        assert all(tag == hex(BLOCK + 1) for method, tag in captured[total_requests:])
        assert not (work / "data/processed").exists()
    return total_requests


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v11-zip", required=True, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        count = run(args.v11_zip, Path(directory))
    print(f"PASS — both v11 entry points; {count} mock requests per block, all three read types; "
          "separate caches, same-block resume and mismatched or absent input block checked.")
