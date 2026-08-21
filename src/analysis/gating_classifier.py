"""Offline reproduction of the 1,098 automated source-level gating labels.

The script reads the frozen 1,098 record identities and the complete verified
source subset for the 250 sampled implementations. It regenerates the
source-derived classification fields and compares them with the frozen output
used in the manuscript.

Address enrichment in the frozen CSV was collected from RPC state during the
original analysis and is reproduced separately by ``address_recheck_189.py``.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DEFAULT_SOURCE_DIR = Path("data/gating_source_subset/source")
DEFAULT_INPUT = Path("data/gating_source_subset/classification_input_1098.csv")
DEFAULT_REFERENCE = Path("data/function_domain_diagnostic_1098.csv")
DEFAULT_OUTPUT = Path("generated/function_domain_diagnostic_1098_source_only.csv")
DEFAULT_MISMATCH = Path("generated/function_domain_diagnostic_1098_mismatches.csv")

STANDARD_ACCESS_CONTROL = {
    "grantRole", "revokeRole", "renounceRole", "_grantRole",
    "_revokeRole", "_setupRole", "_setRoleAdmin",
}
RENOUNCE_FUNCTIONS = {"renounceOwnership", "renounceRole"}
OWNER_MODIFIERS = [
    "onlyOwner", "onlyAdmin", "onlyGovernance", "onlyGovernor",
    "onlyController", "onlyManager", "onlyOperator", "onlyAuthorized",
]
ROLE_CALL = re.compile(
    r"(?:onlyRole|hasRole|_checkRole)\s*\(\s*([^,\)]+(?:\([^\)]*\))?)"
)
CONSTANT_DEFINITION = re.compile(
    r"bytes32\s+(?:public\s+|private\s+|internal\s+|constant\s+)*"
    r"constant\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^;]+);",
    re.MULTILINE,
)

# Keccak-256 fallback. The artifact also lists eth-utils in requirements.txt.
_ROTATION = (
    0, 1, 62, 28, 27,
    36, 44, 6, 55, 20,
    3, 10, 43, 25, 39,
    41, 45, 15, 21, 8,
    18, 2, 61, 56, 14,
)
_ROUND_CONSTANTS = (
    0x0000000000000001, 0x0000000000008082,
    0x800000000000808A, 0x8000000080008000,
    0x000000000000808B, 0x0000000080000001,
    0x8000000080008081, 0x8000000000008009,
    0x000000000000008A, 0x0000000000000088,
    0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B,
    0x8000000000008089, 0x8000000000008003,
    0x8000000000008002, 0x8000000000000080,
    0x000000000000800A, 0x800000008000000A,
    0x8000000080008081, 0x8000000000008080,
    0x0000000080000001, 0x8000000080008008,
)
_MASK64 = (1 << 64) - 1


def _rotl64(value: int, shift: int) -> int:
    shift %= 64
    if shift == 0:
        return value & _MASK64
    return ((value << shift) | (value >> (64 - shift))) & _MASK64


def _keccak_f1600(state: list[int]) -> None:
    for rc in _ROUND_CONSTANTS:
        c = [
            state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^ state[x + 20]
            for x in range(5)
        ]
        d = [c[(x - 1) % 5] ^ _rotl64(c[(x + 1) % 5], 1) for x in range(5)]
        for x in range(5):
            for y in range(5):
                state[x + 5 * y] ^= d[x]
        b = [0] * 25
        for x in range(5):
            for y in range(5):
                old = x + 5 * y
                new_x = y
                new_y = (2 * x + 3 * y) % 5
                b[new_x + 5 * new_y] = _rotl64(state[old], _ROTATION[old])
        for x in range(5):
            for y in range(5):
                state[x + 5 * y] = (
                    b[x + 5 * y]
                    ^ ((~b[(x + 1) % 5 + 5 * y]) & b[(x + 2) % 5 + 5 * y])
                )
        state[0] ^= rc


def keccak256(data: bytes) -> bytes:
    rate = 136
    padded = bytearray(data)
    padded.append(0x01)
    while len(padded) % rate != rate - 1:
        padded.append(0)
    padded.append(0x80)
    state = [0] * 25
    for offset in range(0, len(padded), rate):
        block = padded[offset : offset + rate]
        for lane in range(rate // 8):
            state[lane] ^= int.from_bytes(block[lane * 8 : lane * 8 + 8], "little")
        _keccak_f1600(state)
    output = bytearray()
    while len(output) < 32:
        for lane in range(rate // 8):
            output.extend(state[lane].to_bytes(8, "little"))
            if len(output) >= 32:
                return bytes(output[:32])
        _keccak_f1600(state)
    return bytes(output[:32])


def keccak_text(text: str) -> str:
    return keccak256(text.encode("utf-8")).hex()


class SourceRepository:
    def __init__(self, root: Path):
        self.root = root
        self.source_cache: dict[str, str] = {}
        self.constant_cache: dict[str, dict[str, str]] = {}

    def load(self, implementation: str) -> str:
        key = str(implementation).lower()
        if key not in self.source_cache:
            path = self.root / f"{key}_source.json"
            source = ""
            if path.exists():
                try:
                    source = json.loads(path.read_text(encoding="utf-8")).get(
                        "SourceCode", ""
                    ) or ""
                except (OSError, json.JSONDecodeError, AttributeError):
                    source = ""
            self.source_cache[key] = source
        return self.source_cache[key]

    def constants(self, implementation: str) -> dict[str, str]:
        key = str(implementation).lower()
        if key in self.constant_cache:
            return self.constant_cache[key]
        result: dict[str, str] = {}
        for match in CONSTANT_DEFINITION.finditer(self.load(key)):
            name = match.group(1)
            value = re.sub(r"\s+", " ", match.group(2)).strip()
            k = re.search(r'keccak256\s*\(\s*\\?"([^"\\]+)\\?"', value)
            if k:
                result[name] = keccak_text(k.group(1))
                continue
            h = re.fullmatch(r"0x([0-9a-fA-F]{1,64})", value)
            if h:
                result[name] = h.group(1).rjust(64, "0")
                continue
            if re.fullmatch(r"bytes32\s*\(\s*0\s*\)|0x0+", value):
                result[name] = "00" * 32
        self.constant_cache[key] = result
        return result


def resolve_role_expression(
    expression: str, implementation: str, sources: SourceRepository
) -> tuple[str | None, str]:
    expression = re.sub(r"\s+", " ", expression).strip()
    if re.match(r"getRoleAdmin\s*\(", expression):
        return None, "dynamic_getRoleAdmin"
    if re.search(r"_roles\s*\[", expression):
        return None, "dynamic_roles_mapping"
    if re.fullmatch(r"(?:bytes32\s+)?_?[a-z][A-Za-z0-9_]*", expression):
        return None, "runtime_parameter"
    if re.search(r"\.\s*[A-Za-z_][A-Za-z0-9_]*\s*\(", expression):
        return None, "external_getter"

    constants = sources.constants(implementation)
    qualified = re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]*\.([A-Z][A-Z0-9_]*)", expression
    )
    if qualified:
        name = qualified.group(1)
        if name == "DEFAULT_ADMIN_ROLE":
            return "00" * 32, "default_admin"
        if name in constants:
            return constants[name], "qualified_constant"
        return keccak_text(name), "qualified_convention"

    if re.fullmatch(r"[A-Z][A-Z0-9_]*", expression):
        if expression == "DEFAULT_ADMIN_ROLE":
            return "00" * 32, "default_admin"
        if expression in constants:
            return constants[expression], "source_constant"
        return keccak_text(expression), "bare_convention"

    literal = re.fullmatch(r"0x([0-9a-fA-F]{64})", expression)
    if literal:
        return literal.group(1), "hex_literal"
    return None, "unparseable"


def extract_function(source: str, name: str) -> tuple[str | None, str | None]:
    for match in re.finditer(rf"function\s+{re.escape(name)}\s*\(", source):
        brace = source.find("{", match.end())
        semicolon = source.find(";", match.end())
        if semicolon != -1 and (brace == -1 or semicolon < brace):
            continue
        if brace == -1:
            continue
        signature = source[match.start() : brace]
        depth = 0
        cursor = brace
        while cursor < len(source) and cursor < brace + 3000:
            if source[cursor] == "{":
                depth += 1
            elif source[cursor] == "}":
                depth -= 1
                if depth == 0:
                    break
            cursor += 1
        return signature, source[brace : cursor + 1]
    return None, None


def classify_function(
    source: str,
    function_name: str,
    implementation: str,
    sources: SourceRepository,
) -> tuple[str, str | None, tuple[str | None, str] | None]:
    if not source:
        return "SOURCE_UNAVAILABLE", None, None
    signature, body = extract_function(source, function_name)
    if signature is None:
        return "NOT_IN_SOURCE", None, None
    if re.search(r"\b(internal|private)\b", signature):
        return "INTERNAL", None, None
    if re.search(r"\bonlyOwner\b", signature):
        return "OWNER", None, None
    for modifier in OWNER_MODIFIERS[1:]:
        if re.search(rf"\b{modifier}\b", signature):
            return "OTHER_MODIFIER", modifier, None

    combined = signature + " " + (body or "")
    match = ROLE_CALL.search(combined)
    if match:
        expression = match.group(1).strip()
        role_hex, status = resolve_role_expression(expression, implementation, sources)
        return "ROLE", expression[:60], (role_hex, status)
    if body and re.search(r"msg\.sender|_msgSender\(\)", body):
        return "MSGSENDER_CHECK", None, None
    if re.search(r"\b(public|external)\b", signature):
        return "PUBLIC_UNGATED", None, None
    return "UNCLEAR", None, None


def generate(input_csv: Path, source_dir: Path) -> pd.DataFrame:
    records = pd.read_csv(input_csv)
    sources = SourceRepository(source_dir)
    rows: list[dict[str, Any]] = []
    for record in records.itertuples(index=False):
        function_name = record.function
        if function_name in STANDARD_ACCESS_CONTROL or function_name in RENOUNCE_FUNCTIONS:
            kind, role_expression, role_info = "EXCLUDED_STANDARD", None, None
        else:
            kind, role_expression, role_info = classify_function(
                sources.load(record.impl), function_name, record.impl, sources
            )
        rows.append(
            {
                "proxy_address": record.proxy_address,
                "impl": record.impl,
                "domain": record.domain,
                "function": function_name,
                "gating_kind": kind,
                "role_expr": role_expression,
                "role_hex": role_info[0] if role_info else None,
                "role_expr_status": role_info[1] if role_info else None,
                "stored_controller": str(record.stored_controller).lower(),
                "controller_type": record.controller_type,
            }
        )
    return pd.DataFrame(rows)


def normalize(value: Any) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return ""
    return str(value).strip()


def compare(generated: pd.DataFrame, reference_csv: Path) -> pd.DataFrame:
    reference = pd.read_csv(reference_csv)
    fields = [
        "proxy_address", "impl", "domain", "function", "gating_kind",
        "role_expr", "role_hex", "role_expr_status", "stored_controller",
        "controller_type",
    ]
    mismatches: list[dict[str, Any]] = []
    if len(generated) != len(reference):
        return pd.DataFrame(
            [{"row": -1, "field": "row_count", "generated": len(generated), "reference": len(reference)}]
        )
    for index in range(len(reference)):
        for field in fields:
            left = normalize(generated.iloc[index][field])
            right = normalize(reference.iloc[index][field])
            if left != right:
                mismatches.append(
                    {"row": index, "field": field, "generated": left, "reference": right}
                )
    return pd.DataFrame(mismatches)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Regenerate and verify the 1,098 source-level gating labels."
    )
    parser.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE_DIR)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--reference", type=Path, default=DEFAULT_REFERENCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--mismatch-output", type=Path, default=DEFAULT_MISMATCH)
    parser.add_argument("--no-compare", action="store_true")
    args = parser.parse_args()

    generated = generate(args.input, args.source_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    generated.to_csv(args.output, index=False)

    print(f"Generated records: {len(generated):,}")
    print(f"Unique implementations: {generated['impl'].nunique():,}")
    print(generated["gating_kind"].value_counts().to_string())

    if not args.no_compare:
        mismatches = compare(generated, args.reference)
        if len(mismatches):
            args.mismatch_output.parent.mkdir(parents=True, exist_ok=True)
            mismatches.to_csv(args.mismatch_output, index=False)
            print(f"Reference mismatches: {len(mismatches):,}")
            return 1
        print("Reference mismatches: 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
