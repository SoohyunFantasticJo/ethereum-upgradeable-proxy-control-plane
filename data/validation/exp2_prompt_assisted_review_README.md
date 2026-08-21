# ABI-Difference Prompt-Assisted Audit

## Procedure
Five evidence records were presented per chunk. The deterministic pipeline class was withheld. Each judgment copied `n_removed` and `n_added`, enabling an integrity check against the frozen evidence. Rows that failed the copied-field checks were excluded.

## Interpretation
The audit is a model-assisted consistency check, not human-labeled ground truth. `MIXED_ADD_REMOVE` is not a core pipeline class; for collapsed multiclass comparison it is mapped to `FUNCTION_REMOVED`, and for binary comparison it is treated as a break.
