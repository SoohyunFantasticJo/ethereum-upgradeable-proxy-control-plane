"""Patch validation utilities so relative package paths are normalized and resolved consistently."""
import argparse
import re
import sys
from pathlib import Path

NEW_BODY = '''def _resolve_paths():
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
'''

TARGETS = [
    "emit_exp2_chunks.py", "emit_exp3_chunks.py",
    "collect_exp2.py", "collect_exp3.py",
    "compare_exp2.py", "compare_exp3.py",
    "make_tables_from_csv.py", "show_source.py",
]

FUNC_RE = re.compile(
    r"def _resolve_paths\(\):.*?(?=\n_PATHS = _resolve_paths\(\))",
    re.S)


def patch(path: Path):
    src = path.read_text(encoding="utf-8")
    if "def _resolve_paths():" not in src:
        return "  — "
    if ".resolve()\n        if a.package_root" in src:
        return "already fixed"
    new, n = FUNC_RE.subn(NEW_BODY, src)
    if n == 0:
        return "   "
    path.write_text(new, encoding="utf-8")
    return f" ({n})"


def verify(tools: Path, pkg_root: Path):
    """for each script _resolve_paths() extract only the header and  verify path resolution."""
    import json
    import subprocess
    import tempfile

    results = {}
    for name in TARGETS:
        p = tools / name
        if not p.exists():
            continue
        src = p.read_text(encoding="utf-8")
        marker = "_PATHS = _resolve_paths()"
        if marker not in src:
            results[name] = " "
            continue
        head = src.split(marker)[0] + marker
    # Normalize caller-supplied paths before resolving artifact-relative locations.
        probe = (
            head
            + "\nimport json as _json, sys as _sys\n"
            + "_sys.stdout.write(_json.dumps("
              "{k: str(v) for k, v in _PATHS.items()}))\n"
        )
        tf = (tools / f"_probe_{name}").resolve()
        tf.write_text(probe, encoding="utf-8")
        try:
            r = subprocess.run(
                [sys.executable, str(tf), "--package-root", "."],
                cwd=str(pkg_root), capture_output=True, text=True, timeout=60)
            if r.returncode != 0:
                results[name] = f" : {r.stderr.strip().splitlines()[-1][:100]}"
                continue
            paths = json.loads(r.stdout.strip())
        except Exception as e:
            results[name] = f"verification : {e}"
            continue
        finally:
            tf.unlink(missing_ok=True)

        ev = Path(paths["evidence"])
        rt = Path(paths["root"])
        ok = (ev.is_absolute() and rt.is_absolute()
              and ev.name == "validation_evidence"
              and ev.parent == rt.parent)
        results[name] = (f"OK  root={rt}  evidence={ev}" if ok
                         else f"  root={rt}  evidence={ev}")
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools-dir", required=True)
    ap.add_argument("--package-root", required=True)
    args = ap.parse_args()

    td = Path(args.tools_dir).resolve()
    pr = Path(args.package_root).resolve()
    if not td.exists():
        print(f"[] : {td}", file=sys.stderr)
        sys.exit(2)

    print("=== _resolve_paths()  ===")
    for name in TARGETS:
        p = td / name
        if not p.exists():
            print(f"  [] {name}")
            continue
        print(f"  {name}: {patch(p)}")

    print("\n===   verification (--package-root . ) ===")
    res = verify(td, pr)
    bad = 0
    for name, msg in res.items():
        mark = "O" if msg.startswith("OK") else "X"
        print(f"  [{mark}] {name}")
        print(f"        {msg}")
        if not msg.startswith("OK"):
            bad += 1

    if bad:
        print(f"\n[] {bad}    ")
        sys.exit(1)
    print("\n[]    ")


if __name__ == "__main__":
    main()
