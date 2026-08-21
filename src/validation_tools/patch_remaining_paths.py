"""Remove remaining hard-coded paths and check executable code for legacy path references."""
import argparse
import ast
import re
import sys
from pathlib import Path

HEADER = '''
# --- path resolution (auto-patched) ---
import argparse as _ap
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
        "tables": root / "tables",
    }

_PATHS = _resolve_paths()
# --- end auto-patch ---
'''

FIXES = {
    "make_tables_from_csv.py": [
        (r'SRC\s*=\s*Path\("outputs/final"\)', 'SRC = _PATHS["experiments"]'),
        (r'OUT\s*=\s*SRC\s*/\s*"tables_md"', 'OUT = _PATHS["tables"]'),
        (r'Path\("outputs/experiments_v2"\)', '_PATHS["experiments"]'),
    ],
    "show_source.py": [
        (r'EV\s*=\s*Path\("validation_evidence/exp3"\)', 'EV = _PATHS["evidence"] / "exp3"'),
    ],
}

BAD_TOKENS = ["final_data_package_v6", "final_data_package_v7",
              "outputs/final", "review_responses/exp", "validation_evidence/"]

# files excluded from the checker (scripts containing the patch rules themselves)
SELF_REFERENTIAL = {"patch_tool_paths.py", "patch_remaining_paths.py"}


def patch_file(path: Path) -> list:
    src = path.read_text(encoding="utf-8")
    changes = []
    for pat, rep in FIXES.get(path.name, []):
        new, n = re.subn(pat, rep, src)
        if n:
            src = new
            changes.append(f"{pat[:45]} -> {rep[:45]} ({n})")
    if changes and "_PATHS = _resolve_paths()" not in src:
        m = list(re.finditer(r"^(?:import|from)\s+.+$", src, re.M))
        if m:
            pos = m[-1].end()
            src = src[:pos] + "\n" + HEADER + src[pos:]
            changes.append("insert path-resolution header")
    if changes:
        path.write_text(src, encoding="utf-8")
    return changes


def code_only_hits(path: Path) -> list:
    """docstring·      """
    src = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return [(0, f" : {e}")]

    # collect docstring locations
    doc_spans = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef,
                             ast.AsyncFunctionDef, ast.ClassDef)):
            d = ast.get_docstring(node, clean=False)
            if d and node.body:
                first = node.body[0]
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                    doc_spans.append((first.lineno, getattr(first, "end_lineno", first.lineno)))

    def in_doc(ln):
        return any(a <= ln <= b for a, b in doc_spans)
    # Normalize caller-supplied paths before resolving artifact-relative locations.
    PATH_USE = re.compile(
        r"(?:Path|read_csv|read_parquet|open|glob|joinpath|exists)\s*\(|"
        r"^\s*\w+\s*=\s*[\"']|"
        r"/\s*[\"']")

    hits = []
    for i, line in enumerate(src.split("\n"), 1):
        stripped = line.strip()
        if stripped.startswith("#") or in_doc(i):
            continue
        if "_PATHS" in line:
            continue
        # Processing step.
        if stripped.startswith("- ") or stripped.startswith("|") or stripped.startswith("*"):
            continue
        for tok in BAD_TOKENS:
            if tok in line and PATH_USE.search(line):
                hits.append((i, stripped[:90]))
                break
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools-dir", required=True)
    args = ap.parse_args()
    td = Path(args.tools_dir)
    if not td.exists():
        print(f"[] : {td}", file=sys.stderr)
        sys.exit(2)

    print("===    ===")
    for name in FIXES:
        p = td / name
        if not p.exists():
            print(f"  [] {name} ")
            continue
        ch = patch_file(p)
        print(f"  {name}: {len(ch)}")
        for c in ch:
            print(f"      {c}")

    print("\n===   (docstring· ,  ) ===")
    total = 0
    for p in sorted(td.glob("*.py")):
        if p.name in SELF_REFERENTIAL:
            print(f"  [] {p.name} —   definition ")
            continue
        hits = code_only_hits(p)
        if hits:
            print(f"  {p.name}:")
            for ln, txt in hits:
                print(f"      L{ln}: {txt}")
            total += len(hits)

    if total == 0:
        print("     ")
        sys.exit(0)
    print(f"\n[] {total} ")
    sys.exit(1)


if __name__ == "__main__":
    main()
