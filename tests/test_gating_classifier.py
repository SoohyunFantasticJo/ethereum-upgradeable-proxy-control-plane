"""Verify offline reproduction of the 1,098 source-level gating labels."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "src" / "analysis" / "gating_classifier.py"

spec = importlib.util.spec_from_file_location("gating_classifier", MODULE_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot load {MODULE_PATH}")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def main() -> int:
    generated = module.generate(
        ROOT / "data" / "gating_source_subset" / "classification_input_1098.csv",
        ROOT / "data" / "gating_source_subset" / "source",
    )
    mismatches = module.compare(
        generated,
        ROOT / "data" / "function_domain_diagnostic_1098.csv",
    )
    expected_distribution = {
        "OWNER": 437,
        "EXCLUDED_STANDARD": 248,
        "MSGSENDER_CHECK": 167,
        "PUBLIC_UNGATED": 140,
        "ROLE": 71,
        "OTHER_MODIFIER": 32,
        "UNCLEAR": 3,
    }
    actual_distribution = generated["gating_kind"].value_counts().to_dict()

    errors = []
    if len(generated) != 1098:
        errors.append(f"row count {len(generated)} != 1098")
    if generated["impl"].nunique() != 250:
        errors.append(
            f"implementation count {generated['impl'].nunique()} != 250"
        )
    if actual_distribution != expected_distribution:
        errors.append(
            f"gating distribution {actual_distribution} != {expected_distribution}"
        )
    if len(mismatches):
        errors.append(f"source-derived field mismatches: {len(mismatches)}")

    if errors:
        print("Gating-classifier reproduction: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Gating-classifier reproduction: PASS")
    print("records: 1,098")
    print("implementations: 250")
    print("source-derived field mismatches: 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
