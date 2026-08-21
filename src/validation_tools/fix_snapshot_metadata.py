"""Separate source-evidence and RPC-address-recheck snapshot metadata in audit outputs."""
import argparse
import sys
from pathlib import Path

import pandas as pd

ADDR_COLS = ["operational_owner", "upgrade_controller",
             "resolution_path", "resolution_status", "address_verdict",
             "rpc_address_verdict", "uups_authorize_check"]


def resolve_root(arg):
    if arg:
        return Path(arg)
    return Path(__file__).resolve().parent.parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package-root", default=None)
    args = ap.parse_args()
    root = resolve_root(args.package_root)

    val = root / "validation"
    man = root / "manifests"
    exp = root / "experiments"

    need = [
        val / "exp3_prompt_assisted_labels.csv",
        man / "exp3_prompt_assisted_manifest_enriched.csv",
        exp / "exp3_independent_address_recheck_189.csv",
    ]
    for p in need:
        if not p.exists():
            print(f"[]   : {p}", file=sys.stderr)
            sys.exit(2)

    rck = pd.read_csv(exp / "exp3_independent_address_recheck_189.csv")
    addr_blocks = rck["snapshot_block"].dropna().unique()
    if len(addr_blocks) != 1:
        print(f"[] address recheck   : {addr_blocks}", file=sys.stderr)
        sys.exit(3)
    ADDR_BLOCK = int(addr_blocks[0])
    print(f"address_recheck_block = {ADDR_BLOCK}")

    # Processing step.
    src_block = None
    idx = man / "exp3_evidence_index.csv"
    if idx.exists():
        ei = pd.read_csv(idx)
        if "snapshot_block" in ei.columns:
            vals = ei["snapshot_block"].dropna().unique()
            if len(vals) == 1:
                src_block = int(vals[0])
    if src_block is None:
        enr = pd.read_csv(man / "exp3_prompt_assisted_manifest_enriched.csv")
        if "snapshot_block" in enr.columns:
            vals = enr["snapshot_block"].dropna().unique()
            if len(vals) == 1:
                src_block = int(vals[0])
    print(f"source_snapshot_block = {src_block}")

    if src_block == ADDR_BLOCK:
        print("[]   .   .")

    # ── ground truth ──────────────────────────────
    gt = pd.read_csv(val / "exp3_prompt_assisted_labels.csv")
    if "snapshot_block" in gt.columns:
        gt = gt.drop(columns=["snapshot_block"])
    gt.insert(len(gt.columns), "source_snapshot_block", src_block if src_block else "")
    gt.insert(len(gt.columns), "address_recheck_block",
              [ADDR_BLOCK if pd.notna(v) else "" for v in gt.get(
                  "operational_owner", pd.Series([None]*len(gt)))])
    out1 = val / "exp3_prompt_assisted_labels_final.csv"
    gt.to_csv(out1, index=False)
    print(f"\n: {out1}  ({len(gt)})")

    # ── manifest ──────────────────────────────────
    mf = pd.read_csv(man / "exp3_prompt_assisted_manifest_enriched.csv")
    if "snapshot_block" in mf.columns:
        mf = mf.drop(columns=["snapshot_block"])
    mf["source_snapshot_block"] = src_block if src_block else ""
    # Processing step.
    mf["address_recheck_block"] = ""
    out2 = man / "exp3_prompt_assisted_manifest_final.csv"
    mf.to_csv(out2, index=False)
    print(f": {out2}  ({len(mf)})")

    print("\n:")
    print("  source_snapshot_block  — source/ABI freeze evidence ")
    print("  address_recheck_block  — operational owner / upgrade controller RPC  ")
    print("  manifest   results  address_recheck_block  ")


if __name__ == "__main__":
    main()
