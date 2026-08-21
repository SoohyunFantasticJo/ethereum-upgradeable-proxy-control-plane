"""Parse ABI-difference audit responses and validate copied identifiers and counts against frozen evidence."""
import json
import re
from pathlib import Path

import pandas as pd

# --- path resolution (auto-patched) ---
import argparse as _ap, os as _os
from pathlib import Path as _P

def _resolve_paths():
    p = _ap.ArgumentParser(add_help=False)
    p.add_argument("--package-root", default=None)
    p.add_argument("--input-dir", default=None)
    p.add_argument("--output-dir", default=None)
    a, _ = p.parse_known_args()
    # Normalize caller-supplied paths before resolving artifact-relative locations.
    root = (
        _P(a.package_root).resolve()
        if a.package_root
        else _P(__file__).resolve().parent.parent.parent
    )
    evidence = (
        _P(a.input_dir).resolve()
        if a.input_dir
        else root.parent / "validation_evidence"
    )
    output = (
        _P(a.output_dir).resolve()
        if a.output_dir
        else root / "validation"
    )
    return {
        "root": root,
        "evidence": evidence,
        "responses": root / "scripts" / "review_responses",
        "out": output,
        "chunks": root / "scripts" / "review_chunks",
        "experiments": root / "experiments",
        "manifests": root / "manifests",
        "validation": root / "validation",
        "tables": root / "tables",
    }

_PATHS = _resolve_paths()
# --- end auto-patch ---


EV = _PATHS["evidence"] / "exp2"
RESP = _PATHS["responses"] / "exp2"
OUT = _PATHS["out"]
OUT.mkdir(parents=True, exist_ok=True)

VALID_CLASSES = {
    "NO_CHANGE", "ADDITION_ONLY", "FUNCTION_REMOVED",
    "SIGNATURE_CHANGED", "MIXED_ADD_REMOVE", "INCONCLUSIVE",
}

LINE_RE = re.compile(
    r"^\s*(T\d{4})\s*\|\s*(\w+)\s*\|\s*([hml])\s*\|\s*"
    r"n_removed\s*=\s*(\d+)\s*\|\s*n_added\s*=\s*(\d+)\s*\|\s*(.+?)\s*$",
    re.M)


def canon(f):
    def ts(i):
        t = i.get("type", "")
        if t.startswith("tuple"):
            return f"({','.join(ts(c) for c in i.get('components', []))}){t[5:]}"
        return t
    return f"{f.get('name','')}({','.join(ts(i) for i in f.get('inputs', []))})"


def mutating(abi):
    out = set()
    for f in abi:
        if f.get("type") != "function":
            continue
        if f.get("stateMutability") in ("view", "pure"):
            continue
        if f.get("constant") is True:
            continue
        s = canon(f)
        if s and not s.startswith("("):
            out.add(s)
    return out


def truth(tid):
    """evidence  n_removed / n_added """
    d = EV / tid
    try:
        so = mutating(json.load(open(d / "old_abi.json")))
        sn = mutating(json.load(open(d / "new_abi.json")))
    except Exception:
        return None, None
    return len(so - sn), len(sn - so)


def parse_responses():
    rows = []
    if not RESP.exists():
        raise SystemExit(f"{RESP} .   chunk_NN.txtsave as.")
    for f in sorted(RESP.glob("chunk_*.txt")):
        text = f.read_text(encoding="utf-8")
        found = LINE_RE.findall(text)
        if not found:
            print(f"  [] {f.name}:   ")
        for tid, cls, conf, nrem, nadd, reason in found:
            rows.append({
                "transition_id": tid,
                "prompt_class": cls.strip().upper(),
                "confidence": conf,
                "claimed_n_removed": int(nrem),
                "claimed_n_added": int(nadd),
                "reason": reason.strip(),
                "source_file": f.name,
            })
    return pd.DataFrame(rows)


def main():
    df = parse_responses()
    print(f" : {len(df)}")

    dup = df[df.duplicated("transition_id", keep=False)]
    if len(dup):
        print(f"  []  ID {dup['transition_id'].nunique()}")
        df = df.drop_duplicates("transition_id", keep="last")

    # Processing step.
    checks = []
    for r in df.itertuples():
        t_rem, t_add = truth(r.transition_id)
        if t_rem is None:
            status = "EVIDENCE_MISSING"
        elif r.prompt_class not in VALID_CLASSES:
            status = "INVALID_CLASS"
        elif r.claimed_n_removed != t_rem or r.claimed_n_added != t_add:
            status = "INVALID_COUNT_MISMATCH"
        else:
            status = "OK"
        checks.append({
            "transition_id": r.transition_id,
            "claimed_n_removed": r.claimed_n_removed,
            "actual_n_removed": t_rem,
            "claimed_n_added": r.claimed_n_added,
            "actual_n_added": t_add,
            "prompt_class": r.prompt_class,
            "integrity_status": status,
        })
    chk = pd.DataFrame(checks)
    df = df.merge(chk[["transition_id", "actual_n_removed",
                       "actual_n_added", "integrity_status"]],
                  on="transition_id", how="left")

    df.to_csv(OUT / "exp2_review_raw.csv", index=False)
    chk.to_csv(OUT / "exp2_integrity_report.csv", index=False)

    print("\n===   ===")
    print(chk["integrity_status"].value_counts().to_string())

    bad = chk[chk["integrity_status"] != "OK"]
    if len(bad):
        print(f"\n {len(bad)} —  :")
        print(bad[["transition_id", "claimed_n_removed", "actual_n_removed",
                   "claimed_n_added", "actual_n_added",
                   "integrity_status"]].to_string(index=False))

    valid = df[df["integrity_status"] == "OK"]
    valid.to_csv(OUT / "exp2_review_valid.csv", index=False)
    print(f"\n : {len(valid)}/{len(df)}")

    all_tids = sorted(p.name for p in EV.iterdir()
                      if p.is_dir() and p.name.startswith("T"))
    missing = set(all_tids) - set(df["transition_id"])
    if missing:
        print(f"  {len(missing)}: {sorted(missing)[:20]}")

    if len(valid) < len(all_tids):
        print("\n[]     .")
        print("       ·     .")
    else:
        print("\n[] compare_exp2.py  .")


if __name__ == "__main__":
    main()
