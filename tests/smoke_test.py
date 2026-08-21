"""Verify the artifact directory structure and required row-level and prompt files."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
fails = []

REQUIRED_DIRS = ["sql", "src", "config", "manifests", "data",
                 "frozen_evidence", "prompts", "expected_metrics", "figures"]
REQUIRED_FILES = [
    "README.md", "LICENSE", "requirements.txt",
    "src/report/make_framework_figure.py",
    "src/analysis/gating_classifier.py",
    "src/analysis/address_recheck_189.py",
    "src/analysis/role_identifier_survey.py",
    "tests/test_gating_classifier.py",
    "config/example.env",
    "expected_metrics/expected_metrics.json",
    "ai_prompt_templates_en.txt",
    "data/tables/table_population_flow.csv",
    "data/tables/timelock_delay_corrected.csv",
    "data/gating_source_subset/index.csv",
    "data/gating_source_subset/classification_input_1098.csv",
]
ROWLEVEL = {
    "data/uups_source_diagnostic_240.csv": 240,
    "data/function_domain_diagnostic_1098.csv": 1098,
    "data/transitions_690.csv": 690,
    "data/assessable_transitions_344.csv": 344,
    "data/controller_owner_address_comparison_189.csv": 189,
    "data/negative_class_review_100.csv": 100,
}
EVIDENCE = {
    "frozen_evidence/source_implementations_100": 100,
    "frozen_evidence/abi_pairs_100": 100,
    "frozen_evidence/negative_class_source_100": 100,
}

FINAL_FIGURES = [
    "fig0_framework.pdf", "fig0_framework.png",
    "fig1_proxy_types.png", "fig2_controller_types.png",
    "fig3_activity_by_ctrl.png", "fig4_pbs.png",
    "fig5_upgrade_history.png", "fig6_concentration.png",
    "fig7_validation.png",
]


# Prompt-assisted audits contain three independent 100-record samples.
PROMPT_AUDIT_ROWS = {
    "data/validation/exp2_prompt_assisted_labels.csv": 100,
    "data/validation/exp3_prompt_assisted_labels_final.csv": 100,
    "data/negative_class_review_100.csv": 100,
}

PROMPTS = {
    "prompts/inputs/interface_diff": 20,
    "prompts/inputs/owner_gating": 20,
    "prompts/inputs/negative_class": 20,
}

for d in REQUIRED_DIRS:
    if not (ROOT / d).is_dir():
        fails.append(f"missing dir: {d}")
for f in REQUIRED_FILES:
    if not (ROOT / f).is_file():
        fails.append(f"missing file: {f}")

try:
    import pandas as pd
    for f, n in ROWLEVEL.items():
        p = ROOT / f
        if not p.exists():
            fails.append(f"missing row-level: {f}")
            continue
        got = len(pd.read_csv(p))
        if got != n:
            fails.append(f"{f}: {got} rows, expected {n}")
    for f, n in PROMPT_AUDIT_ROWS.items():
        p = ROOT / f
        if not p.exists():
            fails.append(f"missing prompt audit: {f}")
            continue
        got = len(pd.read_csv(p))
        if got != n:
            fails.append(f"{f}: {got} rows, expected {n}")
except ImportError:
    fails.append("pandas not installed")

for d, n in EVIDENCE.items():
    p = ROOT / d
    got = len([x for x in p.iterdir() if x.is_dir()]) if p.is_dir() else 0
    if got < n:
        fails.append(f"{d}: {got} dirs, expected {n}")

for d, n in PROMPTS.items():
    p = ROOT / d
    got = len(list(p.glob("*.md"))) if p.is_dir() else 0
    if got < n:
        fails.append(f"{d}: {got} chunks, expected {n}")


# Complete verified-source subset used by the automated gating classifier.
source_dir = ROOT / "data/gating_source_subset/source"
source_count = len(list(source_dir.glob("*_source.json"))) if source_dir.is_dir() else 0
if source_count != 250:
    fails.append(f"data/gating_source_subset/source: {source_count} files, expected 250")

sqls = list((ROOT / "sql").glob("*.sql"))
if len(sqls) < 3:
    fails.append(f"sql/: {len(sqls)} files, expected at least 3")

for name in FINAL_FIGURES:
    if not (ROOT / "figures" / name).is_file():
        fails.append(f"missing final figure: figures/{name}")

# Misleading provenance names must not survive in the submitted package.
for p in ROOT.rglob("*"):
    if p.is_file() and any(t in p.name for t in ("human_ground_truth", "human_validation", "manual_validation")):
        fails.append(f"misleading provenance filename: {p.relative_to(ROOT)}")

if fails:
    print("FAIL")
    for f in fails:
        print(f"  {f}")
    sys.exit(1)
print("PASS  all structural checks")
