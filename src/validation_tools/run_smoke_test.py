"""Run the clean-room artifact smoke test, including prompt emit/collect/compare checks and numerical validation."""
import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 16), b""):
            h.update(c)
    return h.hexdigest()


def run(cmd, cwd, log, label=""):
    """from the current working directory . cmd  ."""
    log.append(f"\n$ (cd {cwd}) {' '.join(str(c) for c in cmd)}")
    try:
        r = subprocess.run(cmd, cwd=str(cwd), capture_output=True,
                           text=True, timeout=900)
        out = (r.stdout or "") + (r.stderr or "")
        log.append(out.rstrip())
        log.append(f"[exit {r.returncode}]")
        return r.returncode, out
    except Exception as e:
        log.append(f"[exception] {e}")
        return -1, str(e)


def num(pattern, text, default=None, group=1):
    m = re.search(pattern, text)
    if not m:
        return default
    try:
        return int(m.group(group))
    except Exception:
        return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarball", required=True)
    ap.add_argument("--evidence-tarball", required=True)
    ap.add_argument("--document", default=None)
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()

    tb = Path(args.tarball).resolve()
    ev = Path(args.evidence_tarball).resolve()
    for p in (tb, ev):
        if not p.exists():
            print(f"[] : {p}", file=sys.stderr)
            sys.exit(2)

    log, commands, results = [], [], {}
    started = datetime.now(timezone.utc).isoformat()
    log.append("=" * 74)
    log.append("Clean-room smoke test (v11)")
    log.append(f"  package  : {tb.name}  sha256={sha256(tb)[:16]}...")
    log.append(f"  evidence : {ev.name}  sha256={sha256(ev)[:16]}...")
    log.append(f"  started  : {started}")
    log.append("=" * 74)

    tmp = Path(tempfile.mkdtemp(prefix="smoke_v11_"))
    log.append(f"\ntemporary directory: {tmp}")

    # ── README extract exactly as described in the README ────────────────
    with tarfile.open(tb) as t:
        t.extractall(tmp)
    commands.append(f"tar xzf {tb.name}")
    with tarfile.open(ev) as t:
        t.extractall(tmp)
    commands.append(f"tar xzf {ev.name}")

    pkg = tmp / "final_data_package"
    if not pkg.exists():
        cands = [d for d in tmp.iterdir() if d.is_dir() and (d/"experiments").exists()]
        pkg = cands[0] if cands else None
    evd = tmp / "validation_evidence"

    results["extract"] = bool(pkg and (pkg/"experiments").exists())
    results["evidence_alongside"] = evd.exists()
    log.append(f"package: {pkg}")
    log.append(f"evidence: {evd}  ={evd.exists()}")

    if not results["extract"] or not results["evidence_alongside"]:
        log.append("[]   ")
        _write(tmp, pkg, log, commands, results, args, started)
        sys.exit(1)

    commands.append("cd final_data_package")
    tools = "scripts/tools"

    # Processing step.
    before = {}
    for f in ["exp3_address_by_proxy_type_final.csv",
              "exp3_domain_by_address_recheck_final.csv"]:
        p = pkg / "experiments" / f
        before[f] = sha256(p) if p.exists() else None
        if p.exists():
            p.unlink()

    cmd = [sys.executable, f"{tools}/finalize_exp3_tables.py", "--package-root", "."]
    commands.append(f"python {tools}/finalize_exp3_tables.py --package-root .")
    rc, _ = run(cmd, pkg, log)
    results["exp3_proxy_type_table"] = (
        rc == 0 and (pkg/"experiments"/"exp3_address_by_proxy_type_final.csv").exists())
    results["exp3_domain_table"] = (
        rc == 0 and (pkg/"experiments"/"exp3_domain_by_address_recheck_final.csv").exists())
    ident = [sha256(pkg/"experiments"/f) == h
             for f, h in before.items() if h and (pkg/"experiments"/f).exists()]
    results["regeneration_identical"] = all(ident) if ident else None

    # ── 2. results manifest ─────────────────────────
    mf = pkg / "reproducibility" / "final_results_manifest.json"
    if mf.exists():
        mf.unlink()
    cmd = [sys.executable, f"{tools}/make_results_manifest.py", "--package-root", "."]
    commands.append(f"python {tools}/make_results_manifest.py --package-root .")
    rc, _ = run(cmd, pkg, log)
    results["results_manifest"] = (rc == 0 and mf.exists())

    # Processing step.
    log.append("\n" + "=" * 74)
    log.append("verification  (--package-root .  ,   )")
    log.append("=" * 74)

    for name in ["emit_exp2_chunks.py", "emit_exp3_chunks.py"]:
        cmd = [sys.executable, f"{tools}/{name}", "--package-root", "."]
        commands.append(f"python {tools}/{name} --package-root .")
        rc, out = run(cmd, pkg, log)
        key = "exp2_chunks" if "exp2" in name else "exp3_chunks"
        n_chunk = num(r"\s+(\d+) ", out, 0)
        results[key] = (rc == 0 and n_chunk == 20)
        results[key + "_count"] = n_chunk

    # collect
    cmd = [sys.executable, f"{tools}/collect_exp2.py", "--package-root", "."]
    commands.append(f"python {tools}/collect_exp2.py --package-root .")
    rc, out = run(cmd, pkg, log)
    p2 = num(r" :\s*(\d+)", out, 0)
    ok2 = num(r"OK\s+(\d+)", out, 0)
    if ok2 == 0:
        ok2 = num(r" :\s*(\d+)", out, 0)
    results["exp2_parsed"] = p2
    results["exp2_integrity_ok"] = ok2
    results["exp2_collect"] = (rc == 0 and p2 == 100 and ok2 == 100)

    cmd = [sys.executable, f"{tools}/collect_exp3.py", "--package-root", "."]
    commands.append(f"python {tools}/collect_exp3.py --package-root .")
    rc, out = run(cmd, pkg, log)
    p3 = num(r" :\s*(\d+)", out, 0)
    ok3 = num(r"OK:\s*(\d+)", out, 0)
    results["exp3_parsed"] = p3
    results["exp3_integrity_ok"] = ok3
    results["exp3_collect"] = (rc == 0 and p3 == 100 and ok3 == 100)

    # compare
    cmd = [sys.executable, f"{tools}/compare_exp2.py", "--package-root", "."]
    commands.append(f"python {tools}/compare_exp2.py --package-root .")
    rc, out = run(cmd, pkg, log)
    m = re.search(r"binary agreement:\s*(\d+)\s*/\s*(\d+)", out)
    results["exp2_binary_agreement"] = f"{m.group(1)}/{m.group(2)}" if m else None
    results["exp2_compare"] = (rc == 0 and m is not None
                               and m.group(1) == "100" and m.group(2) == "100")

    cmd = [sys.executable, f"{tools}/compare_exp3.py", "--package-root", "."]
    commands.append(f"python {tools}/compare_exp3.py --package-root .")
    rc, out = run(cmd, pkg, log)
    m = re.search(r"positive agreement:\s*(\d+)\s*/\s*(\d+)", out)
    results["exp3_owner_gating_agreement"] = f"{m.group(1)}/{m.group(2)}" if m else None
    ok_gate = (m is not None and m.group(1) == "100" and m.group(2) == "100")
    m2 = re.search(r"RPC  results :\s*(\d+)\s*/\s*(\d+)", out)
    results["exp3_rpc_recheck_agreement"] = f"{m2.group(1)}/{m2.group(2)}" if m2 else None
    ok_rpc = (m2 is not None and m2.group(1) == "100" and m2.group(2) == "100")
    results["exp3_compare"] = (rc == 0 and ok_gate and ok_rpc)

    # Processing step.
    if args.document and Path(args.document).exists():
        doc = Path(args.document).resolve()
        shutil.copy(doc, pkg / doc.name)
        cmd = [sys.executable, f"{tools}/check_document_numbers.py",
               doc.name, "--package-root", "."]
        commands.append(f"python {tools}/check_document_numbers.py {doc.name} --package-root .")
        rc, out = run(cmd, pkg, log)
        n_checks = num(r" :\s*(\d+)", out, 0)
        results["number_check_items"] = n_checks
        results["number_check_ran"] = n_checks > 0
        results["number_check_passed"] = (rc == 0)

    # Processing step.
    victim = pkg / "experiments" / "exp3_independent_address_recheck_189.csv"
    bak = victim.with_suffix(".csv.bak")
    if victim.exists():
        shutil.move(str(victim), str(bak))
        cmd = [sys.executable, f"{tools}/finalize_exp3_tables.py", "--package-root", "."]
        rc, out = run(cmd, pkg, log)
        results["missing_input_errors"] = (rc != 0 and "  " in out)
        shutil.move(str(bak), str(victim))

    _write(tmp, pkg, log, commands, results, args, started)

    # Processing step.
    REQUIRED = {
        "exp2_parsed": 100, "exp2_integrity_ok": 100,
        "exp2_binary_agreement": "100/100",
        "exp3_parsed": 100, "exp3_integrity_ok": 100,
        "exp3_owner_gating_agreement": "100/100",
        "exp3_rpc_recheck_agreement": "100/100",
    }
    unmet = [f"{k}: {results.get(k)} ( {v})"
             for k, v in REQUIRED.items() if results.get(k) != v]
    fails = [k for k, v in results.items() if v is False]

    if unmet or fails:
        print("\n[]")
        for u in unmet:
            print(f"   : {u}")
        for f in fails:
            print(f"   : {f}")
        sys.exit(1)
    print("\n[] smoke test — verification 6  ")
    sys.exit(0)


def _write(tmp, pkg, log, commands, results, args, started):
    rep = Path(args.tarball).resolve().parent / "smoke_test_output"
    rep.mkdir(exist_ok=True)
    (rep / "smoke_test.log").write_text("\n".join(log) + "\n", encoding="utf-8")

    sh = ["#!/bin/bash",
          "# Clean-room   (README )",
          f"# : {started}",
          "set -e", "",
          "mkdir -p reproduction_test",
          "cd reproduction_test", ""]
    sh += commands
    (rep / "smoke_test_commands.sh").write_text("\n".join(sh) + "\n", encoding="utf-8")

    def mark(v):
        return "true" if v is True else ("false" if v is False else str(v))

    files = []
    if pkg:
        for f in ["experiments/exp3_address_by_proxy_type_final.csv",
                  "experiments/exp3_domain_by_address_recheck_final.csv",
                  "reproducibility/final_results_manifest.json",
                  "reproducibility/document_number_check.csv",
                  "validation/exp2_prompt_assisted_comparison_summary.csv",
                  "validation/exp3_prompt_assisted_comparison_summary.csv"]:
            if (pkg / f).exists():
                files.append(f)
        for d in ["scripts/review_chunks/exp2", "scripts/review_chunks/exp3"]:
            p = pkg / d
            if p.exists():
                files.append(f"{d}/ ({len(list(p.glob('*.md')))} chunks)")

    summary = f"""# Clean-room Smoke Test Summary (v11)

```
tested_from_clean_extraction: {mark(results.get('extract'))}
evidence_alongside_package: {mark(results.get('evidence_alongside'))}
started_utc: {started}
```

## commands_run

README    `--package-root .`  .
  .

```bash
{chr(10).join(commands)}
```

# Processing step.

|  | results |
|---|---|
| package   and   | {mark(results.get('extract'))} |
| evidence package   | {mark(results.get('evidence_alongside'))} |
| exp3 proxy-type    | {mark(results.get('exp3_proxy_type_table'))} |
| exp3 domain    | {mark(results.get('exp3_domain_table'))} |
|  results   | {mark(results.get('regeneration_identical'))} |
| results manifest  | {mark(results.get('results_manifest'))} |

# Processing step.

|  | results |
|---|---|
| emit_exp2_chunks.py | {mark(results.get('exp2_chunks'))} ( {results.get('exp2_chunks_count')}) |
| emit_exp3_chunks.py | {mark(results.get('exp3_chunks'))} ( {results.get('exp3_chunks_count')}) |
| collect_exp2.py | {mark(results.get('exp2_collect'))} |
| collect_exp3.py | {mark(results.get('exp3_collect'))} |
| compare_exp2.py | {mark(results.get('exp2_compare'))} |
| compare_exp3.py | {mark(results.get('exp3_compare'))} |

# Processing step.

|  |  |  |
|---|---|---|
| exp2 parsed decisions | {results.get('exp2_parsed')} | 100 |
| exp2 integrity OK | {results.get('exp2_integrity_ok')} | 100 |
| exp2 binary agreement | {results.get('exp2_binary_agreement')} | 100/100 |
| exp3 parsed decisions | {results.get('exp3_parsed')} | 100 |
| exp3 integrity OK | {results.get('exp3_integrity_ok')} | 100 |
| exp3 owner-gating positive agreement | {results.get('exp3_owner_gating_agreement')} | 100/100 |
| exp3 RPC recheck agreement | {results.get('exp3_rpc_recheck_agreement')} | 100/100 |

# Processing step.

|  | results |
|---|---|
|    | {mark(results.get('number_check_ran'))} ( {results.get('number_check_items')}) |
|    | {mark(results.get('number_check_passed'))} |
|      | {mark(results.get('missing_input_errors'))} |

## files_generated

{chr(10).join('- ' + f for f in files) if files else '- ()'}

## failures

{chr(10).join('- ' + k for k, v in results.items() if v is False) or '- '}

## remaining_non_reproducible_components

  package      .

- Processed Parquet inputs are distributed directly in `data/processed/`.
- Etherscan ·ABI overall  — verification  200 evidence 
- BigQuery   results —  API    
- Alchemy archive RPC  —      

**  **

- verification  200 collect judgments· · (evidence )
-   
- exp3   results aggregation
- results manifest and   

**  **

- 46,811    overall 
- 189 RPC   (results CSV )
"""
    (rep / "smoke_test_summary.md").write_text(summary, encoding="utf-8")

    print(f"\n:")
    for f in ["smoke_test.log", "smoke_test_commands.sh", "smoke_test_summary.md"]:
        print(f"  {rep / f}")

    if not args.keep:
        shutil.rmtree(tmp, ignore_errors=True)
    else:
        print(f"\ntemporary directory : {tmp}")


if __name__ == "__main__":
    main()
