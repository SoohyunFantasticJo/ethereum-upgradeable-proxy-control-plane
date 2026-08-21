"""Add package-relative path arguments to the prompt-audit utilities."""
import re
import sys
from pathlib import Path
import argparse

HEADER = '''
# --- path resolution (auto-patched) ---
import argparse as _ap, os as _os
from pathlib import Path as _P

def _resolve_paths():
    p = _ap.ArgumentParser(add_help=False)
    p.add_argument("--package-root", default=None)
    p.add_argument("--input-dir", default=None)
    p.add_argument("--output-dir", default=None)
    a, _ = p.parse_known_args()
    root = _P(a.package_root) if a.package_root else _P(__file__).resolve().parent.parent.parent
    return {
        "root": root,
        "evidence": _P(a.input_dir) if a.input_dir else root.parent / "validation_evidence",
        "responses": root / "scripts" / "review_responses",
        "out": _P(a.output_dir) if a.output_dir else root / "validation",
        "chunks": root / "scripts" / "review_chunks",
        "experiments": root / "experiments",
        "manifests": root / "manifests",
        "validation": root / "validation",
    }

_PATHS = _resolve_paths()
# --- end auto-patch ---
'''

REPLACEMENTS = [
    (r'EV\s*=\s*Path\("validation_evidence/exp2"\)',
     'EV = _PATHS["evidence"] / "exp2"'),
    (r'EV\s*=\s*Path\("validation_evidence/exp3"\)',
     'EV = _PATHS["evidence"] / "exp3"'),
    (r'RESP\s*=\s*Path\("review_responses/exp2"\)',
     'RESP = _PATHS["responses"] / "exp2"'),
    (r'RESP\s*=\s*Path\("review_responses/exp3"\)',
     'RESP = _PATHS["responses"] / "exp3"'),
    (r'OUT\s*=\s*Path\("outputs/final/validation"\)',
     'OUT = _PATHS["out"]'),
    (r'OUT\s*=\s*Path\("review_chunks/exp2"\)',
     'OUT = _PATHS["chunks"] / "exp2"'),
    (r'OUT\s*=\s*Path\("review_chunks/exp3"\)',
     'OUT = _PATHS["chunks"] / "exp3"'),
    (r'PKG\s*=\s*Path\("final_data_package_v[67]"\)',
     'PKG = _PATHS["root"]'),
    (r'RCK\s*=\s*Path\("outputs/final/exp3_independent_address_recheck_189\.csv"\)',
     'RCK = _PATHS["experiments"] / "exp3_independent_address_recheck_189.csv"'),
    (r'pd\.read_csv\("outputs/final/exp2_revised_transition_results\.csv"\)',
     'pd.read_csv(_PATHS["experiments"] / "exp2_revised_transition_results.csv")'),
    (r'pd\.read_csv\("outputs/final/exp3_prompt_assisted_manifest_enriched\.csv"\)',
     'pd.read_csv(_PATHS["manifests"] / "exp3_prompt_assisted_manifest_enriched.csv")'),
    (r'pd\.read_csv\("outputs/final/exp3_independent_address_recheck_189\.csv"\)',
     'pd.read_csv(_PATHS["experiments"] / "exp3_independent_address_recheck_189.csv")'),
    (r'pd\.read_parquet\("data/processed/risk_metrics\.parquet"\)',
     'pd.read_parquet(_PATHS["root"].parent / "data/processed/risk_metrics.parquet")'),
]

TARGETS = ["collect_exp2.py", "collect_exp3.py",
           "compare_exp2.py", "compare_exp3.py",
           "emit_exp2_chunks.py", "emit_exp3_chunks.py"]


def patch(path: Path) -> list:
    src = path.read_text(encoding="utf-8")
    if "_PATHS = _resolve_paths()" in src:
        return [" "]
    changes = []
    for pat, rep in REPLACEMENTS:
        new, n = re.subn(pat, rep, src)
        if n:
            src = new
            changes.append(f"{pat[:50]} -> {rep[:50]} ({n})")
    # Processing step.
    m = list(re.finditer(r"^(?:import|from)\s+.+$", src, re.M))
    if m:
        pos = m[-1].end()
        src = src[:pos] + "\n" + HEADER + src[pos:]
        changes.append("insert path-resolution header")
    path.write_text(src, encoding="utf-8")
    return changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools-dir", required=True)
    args = ap.parse_args()
    td = Path(args.tools_dir)
    if not td.exists():
        print(f"[] : {td}", file=sys.stderr)
        sys.exit(2)

    total = 0
    for name in TARGETS:
        p = td / name
        if not p.exists():
            print(f"  [] {name} ")
            continue
        ch = patch(p)
        print(f"  {name}: {len(ch)}")
        for c in ch:
            print(f"      {c}")
        total += len(ch)

    # Processing step.
    print("\n===     ===")
    BAD = ["final_data_package_v6", "outputs/final",
           '"review_responses/exp', '"validation_evidence/']
    found = False
    for p in sorted(td.glob("*.py")):
        s = p.read_text(encoding="utf-8")
        for b in BAD:
            for i, line in enumerate(s.split("\n"), 1):
                if b in line and "_PATHS" not in line and not line.strip().startswith("#"):
                    print(f"  {p.name}:{i}  {line.strip()[:80]}")
                    found = True
    if not found:
        print("   ")
    sys.exit(0 if not found else 1)


if __name__ == "__main__":
    main()
