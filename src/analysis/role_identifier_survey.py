"""Survey role-expression patterns in the 250-source gating subset.

This diagnostic documents the expression forms that motivated the role-identifier
parser used by ``gating_classifier.py``. It does not alter manuscript results.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

DEFAULT_CLASSIFICATIONS = Path("data/function_domain_diagnostic_1098.csv")
DEFAULT_SOURCE_DIR = Path("data/gating_source_subset/source")
DEFAULT_OUTPUT = Path("generated/role_identifier_expression_survey.csv")

ARGUMENT_PATTERN = re.compile(
    r"(?:onlyRole|hasRole|_checkRole)\s*\(\s*([^,\)]+)", re.MULTILINE
)
CONSTANT_PATTERN = re.compile(
    r"bytes32\s+(?:public\s+|private\s+|internal\s+)?constant\s+"
    r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^;]+);",
    re.MULTILINE,
)


def load_source(source_dir: Path, implementation: str) -> str:
    path = source_dir / f"{str(implementation).lower()}_source.json"
    if not path.exists():
        return ""
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("SourceCode", "") or ""
    except (OSError, json.JSONDecodeError, AttributeError):
        return ""


def classify_expression(expression: str) -> str:
    expression = expression.strip()
    if re.fullmatch(r"[A-Z][A-Z0-9_]*", expression):
        return "BARE_CONSTANT"
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*\.[A-Z][A-Z0-9_]*", expression):
        return "QUALIFIED_CONSTANT"
    if re.match(r"getRoleAdmin\s*\(", expression):
        return "GET_ROLE_ADMIN"
    if re.match(r"keccak256\s*\(", expression):
        return "KECCAK_LITERAL"
    if re.fullmatch(r"_?[a-z][A-Za-z0-9_]*", expression):
        return "LOCAL_VARIABLE_OR_PARAMETER"
    if re.match(r"[A-Za-z_][A-Za-z0-9_]*\s*\(", expression):
        return "FUNCTION_CALL"
    if re.fullmatch(r"0x[0-9a-fA-F]{64}", expression):
        return "HEX_LITERAL"
    return "OTHER"


def main() -> int:
    parser = argparse.ArgumentParser(description="Survey onlyRole/hasRole expression forms.")
    parser.add_argument("--classifications", type=Path, default=DEFAULT_CLASSIFICATIONS)
    parser.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    classifications = pd.read_csv(args.classifications)
    implementations = classifications.loc[
        classifications["gating_kind"] == "ROLE", "impl"
    ].drop_duplicates()

    expression_counts: Counter[str] = Counter()
    expression_implementations: defaultdict[str, set[str]] = defaultdict(set)
    constant_count = 0

    for implementation in implementations:
        source = load_source(args.source_dir, implementation)
        for match in ARGUMENT_PATTERN.finditer(source):
            expression = re.sub(r"\s+", " ", match.group(1)).strip()
            expression_counts[expression] += 1
            expression_implementations[expression].add(implementation)
        constant_count += sum(1 for _ in CONSTANT_PATTERN.finditer(source))

    rows = []
    for expression, count in expression_counts.items():
        rows.append(
            {
                "expression": expression,
                "expression_type": classify_expression(expression),
                "occurrences": count,
                "implementations": len(expression_implementations[expression]),
            }
        )
    result = pd.DataFrame(rows).sort_values(
        ["occurrences", "expression"], ascending=[False, True]
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False)

    print(f"ROLE-classified implementations: {len(implementations):,}")
    print(f"Distinct role expressions: {len(result):,}")
    print(f"bytes32 constant definitions observed: {constant_count:,}")
    if len(result):
        print(result.groupby("expression_type")["occurrences"].sum().sort_values(ascending=False).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
