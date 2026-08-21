# Replication Artifact

**Article:** Administrative Control-Plane Security in Ethereum Upgradeable Proxies: A Large-Scale Measurement Study  
**Journal:** International Journal of Information Security  
**Authors:** Soohyun Jo; Hoh Peter In

This Git-ready package contains the frozen inputs, outputs, code, prompts, and
numerical checks used for the manuscript. The exact paper snapshot should be
identified by a Git release tag when the repository is published.

---

## Layout

```
sql/                  BigQuery queries for population construction
src/                  Measurement pipeline
  collect/            Event and activity collection
  detect/             Proxy-type detection
  resolve/            Controller resolution
  metrics/            Score computation
  history/            Upgrade lineage
  report/             Table and figure generation
  analysis/           Revision analyses
  validation_tools/   Classification collection and verification
config/               Event topics, storage slots, domain rules, example.env
data/                 Row-level outputs and aggregate tables
frozen_evidence/      Frozen inputs for the classification samples
prompts/              Prompt templates, inputs as presented, and outputs
manifests/            Sample and audit manifests
expected_metrics/     Reported values checked against artifact outputs
tests/                Structural, numerical, and classifier-reproduction checks
docs/                 Reproduction notes for added analysis modules
figures/              Figures
```

---

## Quick check

```bash
pip install -r requirements.txt
python tests/smoke_test.py
python tests/test_expected_metrics.py
python tests/test_gating_classifier.py
```

`smoke_test.py` verifies directory structure, row counts of the row-level
outputs, and the number of frozen evidence directories and prompt files.

`test_expected_metrics.py` compares values reported in the manuscript
against values recomputed from the artifact. Discrepancies are listed in
`expected_metrics/paper_value_checks.csv` with both figures side by side.

`test_gating_classifier.py` regenerates all 1,098 source-derived gating
classifications from the complete 250-source subset and verifies zero mismatches
against the frozen manuscript output.

---

## Row-level outputs

| File | Rows | Manuscript reference |
|---|---|---|
| `data/uups_source_diagnostic_240.csv` | 240 | UUPS authorization diagnostics |
| `data/function_domain_diagnostic_1098.csv` | 1,098 | Automated source-level gating classifications |
| `data/transitions_690.csv` | 690 | Implementation transitions |
| `data/assessable_transitions_344.csv` | 344 | ABI-assessable implementation transitions used in Table 13 |
| `data/controller_owner_address_comparison_189.csv` | 189 | Operational owner vs upgrade controller |
| `data/negative_class_review_100.csv` | 100 | Prompt-assisted pipeline-negative audit |
| `data/external_agreement_proxy_type.csv` | — | External cross-check, proxy type |
| `data/external_agreement_controller_category.csv` | — | External cross-check, controller category |
| `data/beacon_alignment_proxy_level.parquet` | — | Beacon reference-interval alignment |
| `data/temporal_windows_proxy_level.parquet` | — | 30/90/365-day activity windows |

Aggregate tables are under `data/tables/`, `data/experiments/`,
`data/validation/`, and `data/revision_analyses/`.

---

## Data collection

Processed Parquet inputs required to regenerate the reported tables and figures
are included under `data/processed/`. Large raw chain extracts and API credentials
are not redistributed. SQL recollection procedures are provided in `sql/`.

Queries in `sql/` were extracted from the pipeline modules that issue them.
Runtime substitutions appear as `{placeholders}`.

| File | Produces |
|---|---|
| `collect_erc1967_candidates.sql` | Event candidates over the observation window |
| `collect_activity.sql` | Direct transaction counts and unique callers |
| `collect_upgrade_events.sql` | Upgrade, admin-change, and beacon-change events |
| `collect_creation_blocks.sql` | Contract creation blocks |
| `collect_recent_activity_and_beacon.sql` | Trailing-window activity; beacon reference intervals |

Running these requires a Google Cloud project with BigQuery access, an
archive-capable RPC endpoint, and a block-explorer API key. Copy
`config/example.env` to `.env` and fill in the values.

---

## Automated classification and prompt-assisted audits

`data/function_domain_diagnostic_1098.csv` contains **1,098 automated
source-level gating classifications** from 250 unique implementations. Release
v11 includes the classifier implementation in
`src/analysis/gating_classifier.py` and the complete verified-source subset in
`data/gating_source_subset/source/`. The source-derived labels can be regenerated
offline and checked with:

```bash
python src/analysis/gating_classifier.py
python tests/test_gating_classifier.py
```

A successful run reproduces 1,098 records from 250 implementations with zero
source-derived field mismatches. The automated labels produced the aggregate
gating distribution and selected the owner-gated implementations used for the
189-record deterministic source/RPC address comparison. They are not
human-labeled ground truth.

Three separate 100-record samples were audited with the service-displayed model
label **Opus 5** under fixed prompt templates originally used for the audits, five records per chunk:

- 100 ABI-difference records,
- 100 automated owner-gating-positive records, and
- 100 pipeline-negative records (50 `MSGSENDER_CHECK` and 50 `PUBLIC_UNGATED`).

For international review, `prompts/templates/` and `prompts/inputs/` provide English translations prepared for international review of the original prompt materials, while `prompts/outputs/` and `data/validation/` provide English-translated rationale text with all structured labels, identifiers, copied fields, counts, and verdicts preserved. The translated prompts were not rerun. The
automated or deterministic pipeline label was withheld from each audit prompt.
A verification script checks copied identifiers and evidence fields; all 300
audit judgments passed those integrity checks.

The audits are model-assisted consistency diagnostics, not independent human
validation. The provider-side model snapshot/API identifier, system context, and
decoding parameters were not recorded, so generative rerun equivalence is not
claimed. The package supports auditability through frozen prompts, inputs, outputs,
and their links to evidence.

---

## Reproduction scope

Fully runnable from this artifact without external services:

```bash
python tests/smoke_test.py
python src/report/make_framework_figure.py
python src/report/make_figures.py
python src/report/build_expected_metrics.py --check
python tests/test_gating_classifier.py
```

These commands verify package structure, regenerate the conceptual framework and
the seven data-dependent manuscript figures, recompute 69 manuscript checkpoints,
and reproduce the 1,098 source-derived gating labels. A successful numerical check
reports `mismatch: 0`, and the classifier check reports zero source-derived field
mismatches.

The artifact also includes the collection, classification, controller-resolution,
history, and revision-analysis source modules used to produce the frozen outputs.
The complete verified-source subset for the 250-implementation automated gating
sample is redistributed, so the 1,098 source-derived labels are reproducible
offline. The RPC-derived address-enrichment fields and the separate 189-record
address follow-up remain snapshot-dependent; the live recollection procedure is
provided in `src/analysis/address_recheck_189.py`, while the manuscript uses the
frozen snapshot output.

Other upstream stages are preserved for provenance rather than one-click full-
population recollection: the complete source/ABI cache outside the 250-source
subset, raw BigQuery exports, and archive-RPC responses are not redistributed.
Their reduced analysis populations, sampled transitions, SQL recollection
procedures, frozen evidence, and environment specification are included. Re-
running those upstream stages requires BigQuery access, an archive-capable RPC
endpoint, a block-explorer API key, and recollection of the excluded inputs listed
in `data/excluded_inputs.json`.

Sampling used `numpy.random.seed(42)`. Sample manifests are in `manifests/`.

---

## Limitations

- Role members cannot be enumerated for most implementations, so role-based
  co-attribution is not measured.
- ABI is unavailable for a substantial share of sampled transitions.
- Address resolution is possible for a minority of domain functions.
- Deployment block coverage is incomplete, and markedly lower for proxies
  whose controller could not be resolved.
- Controllers are observed at a single snapshot; event-time controllers are
  not reconstructed for the full population.
- An address does not establish organizational identity.
- The automated gating classifier uses regular expressions and bounded brace matching rather than complete Solidity semantic analysis.


## Manuscript analysis-set map

The analysis sets are related but not nested. The standard-proxy union contains 39,701 records; the implementation-resolved PBS-eligible set contains 39,699; the controller-pipeline set contains 39,628; and their intersection contains 39,626. PBS figures use the 39,699-record PBS-eligible set, whereas controller and candidate-composite analyses use the 39,628-record controller-pipeline set. `data/tables/table_population_flow.csv` records the complete flow.

## Citation and release

The manuscript identifies this package as the public GitHub replication repository.
Create the release tag `v11.0` for the submitted snapshot and provide the
repository URL through the submission system. The source code, included processed
inputs, frozen evidence, row-level outputs, and numerical checks define the released
artifact snapshot.


## English localization of prompt-assisted materials

The prompt-assisted audits were originally conducted with non-English prompt text. For international review, this release provides English translations prepared for international review of all prompt templates, instantiated prompt files, model-output rationales, source-code comments, diagnostic messages, and explanatory data fields. Structured classifications, identifiers, copied evidence fields, counts, addresses, code snippets, and numerical results are unchanged. The translated prompts were not rerun; exact lexical or generative rerun equivalence is not claimed.
