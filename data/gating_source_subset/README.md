# Verified source subset for automated gating classification

This directory contains the verified contract-source responses for all 250
implementations used to produce `data/function_domain_diagnostic_1098.csv`.
The files are stored as returned by the block-explorer source-code endpoint.

## Contents

- `source/`: 250 source-response JSON files, one per implementation
- `index.csv`: file listing and implementation addresses
- `classification_input_1098.csv`: the frozen 1,098 record identities and
  non-source fields required by the offline classifier

## Reproduce the source-derived classifications

From the artifact root:

```bash
python src/analysis/gating_classifier.py
```

The command writes:

```text
generated/function_domain_diagnostic_1098_source_only.csv
```

and compares the following source-derived fields with the frozen manuscript
output:

- record identity (`proxy_address`, `impl`, `domain`, `function`)
- `gating_kind`
- `role_expr`
- `role_hex`
- `role_expr_status`
- stored controller and controller category copied from the frozen input

A successful run reports `Reference mismatches: 0`.

The address-enrichment fields in the frozen 1,098-row output were collected
from RPC state during the original analysis. The separate 189-record address
comparison and its collection script document that snapshot-dependent stage.
