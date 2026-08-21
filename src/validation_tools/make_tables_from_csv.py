"""Generate regression tables from CSV outputs without manual transcription."""
from pathlib import Path
import pandas as pd

# --- path resolution (auto-patched) ---
import argparse as _ap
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


SRC = _PATHS["experiments"]
OUT = _PATHS["tables"]
OUT.mkdir(parents=True, exist_ok=True)

LABEL = {
    "log_tx":"log(tx)", "log_callers":"log()",
    "contract_age_mo":" ()", "deployment_year":" ",
    "is_uups":"UUPS", "is_beacon":"Beacon",
    "yr_2020":"2020","yr_2021":"2021","yr_2022":"2022",
    "yr_2024":"2024","yr_2025":"2025","yr_2026":"2026",
}

def md(path, title, note=""):
    d = pd.read_csv(path)
    lines = [f"**{title}**",""]
    if note: lines += [note, ""]
    lines += ["|  |  | 95% CI | p |","|---|---|---|---|"]
    for r in d.itertuples():
        if r.variable == "const": continue
        p = "<0.001" if r.p_value == 0 else f"{r.p_value:.3f}"
        lines.append(f"| {LABEL.get(r.variable, r.variable)} | {r.odds_ratio:.3f} "
                     f"| [{r.ci_lower:.3f}, {r.ci_upper:.3f}] | {p} |")
    return "\n".join(lines) + "\n"

miss = pd.read_csv(SRC / "exp6v4_missing_creation_summary.csv").iloc[0]
note = (f"    {int(miss.n_creation_missing)} records "
        f"(n={int(miss.n_before_fix):,} → {int(miss.n_after_fix):,}).")

blocks = []
for f, t in [("exp6v4_governance_cohort.csv", "Table R2 —   ,   ( 2023)"),
             ("exp6v4_eoa_cohort.csv",        "Table R3 — EOA ,   ( 2023)")]:
    p = SRC / f
    if p.exists():
        blocks.append(md(p, t, note))
        print(f": {t}")

for f, t in [("exp6v3_A_spec1_age.csv", "Table R1 —   ,  ()"),
             ("exp6v3_B_spec1_age.csv", "Table R1b — EOA ,  ()")]:
    p = _PATHS["experiments"] / f
    if p.exists():
        blocks.append(md(p, t))
        print(f": {t}")

(OUT / "regression_tables.md").write_text("\n\n".join(blocks), encoding="utf-8")
print(f"\n→ {OUT/'regression_tables.md'}")
print("\n     .   .")
