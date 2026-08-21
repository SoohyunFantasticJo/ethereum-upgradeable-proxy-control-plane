"""Parse owner-gating audit responses and validate copied identifiers, contracts, and modifiers."""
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


EV = _PATHS["evidence"] / "exp3"
RESP = _PATHS["responses"] / "exp3"
OUT = _PATHS["out"]
OUT.mkdir(parents=True, exist_ok=True)

GATE_CLASSES = {
    "CONFIRMED_OWNER_GATED", "OTHER_ROLE_GATED", "CUSTOM_GATE",
    "PUBLIC_OR_SELF_SERVICE", "WRONG_FUNCTION", "WRONG_OVERRIDE",
    "INCONCLUSIVE",
}
ADDR_CLASSES = {
    "SAME_ADDRESS", "DIFFERENT_ADDRESS", "UPGRADE_CONTROLLER_UNRESOLVED",
    "OPERATIONAL_OWNER_UNRESOLVED", "NOT_OWNER_AUTHORIZED_UUPS",
    "INCONCLUSIVE",
}

LINE_RE = re.compile(
    r"^\s*(I\d{3})\s*\|\s*(\w+)\s*\|\s*(\w+)\s*\|\s*([hml])\s*\|\s*"
    r"contract\s*=\s*([^|]+?)\s*\|\s*modifier\s*=\s*([^|]+?)\s*\|\s*(.+?)\s*$",
    re.M)


def load_source_text(iid):
    d = EV / iid
    try:
        raw = json.load(open(d / "source.json")).get("SourceCode", "") or ""
    except Exception:
        return ""
    s = raw.strip()
    if s.startswith("{{") and s.endswith("}}"):
        s = s[1:-1]
    if s.startswith("{"):
        try:
            j = json.loads(s)
            if "sources" in j and isinstance(j["sources"], dict):
                return "\n".join(v.get("content", "") for v in j["sources"].values())
            parts = [v["content"] for v in j.values()
                     if isinstance(v, dict) and "content" in v]
            if parts:
                return "\n".join(parts)
        except Exception:
            pass
    return raw


def parse_responses():
    rows = []
    if not RESP.exists():
        raise SystemExit(f"{RESP} .   chunk_NN.txtsave as.")
    for f in sorted(RESP.glob("chunk_*.txt")):
        text = f.read_text(encoding="utf-8")
        found = LINE_RE.findall(text)
        if not found:
            print(f"  [] {f.name}:   ")
        for iid, gate, addr, conf, contract, modifier, reason in found:
            rows.append({
                "impl_id": iid,
                "gating_class": gate.strip().upper(),
                "address_verdict": addr.strip().upper(),
                "confidence": conf,
                "claimed_contract": contract.strip(),
                "claimed_modifier": modifier.strip(),
                "reason": reason.strip(),
                "source_file": f.name,
            })
    return pd.DataFrame(rows)


def main():
    df = parse_responses()
    print(f" : {len(df)}")

    df = df.drop_duplicates("impl_id", keep="last")

    checks = []
    for r in df.itertuples():
        src = load_source_text(r.impl_id)
        meta_p = EV / r.impl_id / "meta.json"
        meta = json.load(open(meta_p)) if meta_p.exists() else {}

        problems = []
        if r.gating_class not in GATE_CLASSES:
            problems.append("INVALID_GATE_CLASS")
        if r.address_verdict not in ADDR_CLASSES:
            problems.append("INVALID_ADDR_CLASS")
        if not src:
            problems.append("SOURCE_MISSING")
        else:
            # Processing step.
            c = r.claimed_contract
            if c and c.lower() not in ("none", "n/a", "-"):
                if not re.search(rf"\b(contract|library|interface)\s+{re.escape(c)}\b", src):
                    problems.append("CONTRACT_NOT_IN_SOURCE")
            # Processing step.
            mods = [m.strip() for m in r.claimed_modifier.split(",")
                    if m.strip() and m.strip().lower() not in ("none", "n/a", "-")]
            for m in mods:
                if not re.search(rf"\bmodifier\s+{re.escape(m)}\b", src) and \
                   not re.search(rf"\b{re.escape(m)}\b", src):
                    problems.append(f"MODIFIER_NOT_IN_SOURCE:{m}")
            # Processing step.
            fn = meta.get("function")
            if fn and r.gating_class != "WRONG_FUNCTION":
                if not re.search(rf"function\s+{re.escape(fn)}\s*\(", src):
                    problems.append("TARGET_FUNCTION_NOT_IN_SOURCE")

        status = "OK" if not problems else ";".join(problems)
        checks.append({
            "impl_id": r.impl_id,
            "target_function": meta.get("function"),
            "etherscan_contract_name": meta.get("etherscan_contract_name"),
            "claimed_contract": r.claimed_contract,
            "claimed_modifier": r.claimed_modifier,
            "gating_class": r.gating_class,
            "address_verdict": r.address_verdict,
            "integrity_status": status,
        })

    chk = pd.DataFrame(checks)
    df = df.merge(chk[["impl_id", "integrity_status"]], on="impl_id", how="left")

    df.to_csv(OUT / "exp3_review_raw.csv", index=False)
    chk.to_csv(OUT / "exp3_integrity_report.csv", index=False)

    print("\n===   ===")
    ok = (chk["integrity_status"] == "OK").sum()
    print(f"OK: {ok}/{len(chk)}")
    bad = chk[chk["integrity_status"] != "OK"]
    if len(bad):
        print(f"\n {len(bad)} —  :")
        print(bad[["impl_id", "target_function", "claimed_contract",
                   "claimed_modifier", "integrity_status"]].to_string(index=False))

    valid = df[df["integrity_status"] == "OK"]
    valid.to_csv(OUT / "exp3_review_valid.csv", index=False)

    all_iids = sorted(p.name for p in EV.iterdir()
                      if p.is_dir() and p.name.startswith("I"))
    missing = set(all_iids) - set(df["impl_id"])
    if missing:
        print(f"\n  {len(missing)}: {sorted(missing)[:20]}")

    if len(valid) < len(all_iids):
        print("\n[] ·     .")
    else:
        print("\n[] compare_exp3.py  .")


if __name__ == "__main__":
    main()
