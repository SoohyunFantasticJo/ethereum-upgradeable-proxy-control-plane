# E13. Source- and state-based audit of authority attribution

This supplement records what the authors' fixed-block audit found about the paths assigned by the resolver. The three CSV files transcribe aggregate counts from the authors' E13 run report. The checker recomputes margins, ratios and nominal Wilson intervals from those counts. The case-level audit rows, evidence files and individual weights used for the restricted concentration summaries were unavailable for this release. Reconstructing an adjudication, sample membership or a restricted N50 from individual records requires those inputs. The full-population address-grouping result has a separate record-level reproduction in the main supplement.

## Sampling frame

The E9 inventory contained 30,704 resolved proxy records. Seven E9 path labels accounted for 30,307 records. The 397 records labelled as lacking an implementation fell outside the design. Within the seven paths, 516 Beacon-stop records had no upstream nominee. This leaves 29,791 records in the six nominating strata. Frame weights in `audit_by_path.csv` are percentages of the composite activity weight of all 30,704.

The authors froze 160 records before inspecting source availability or case verdicts. They sorted the E9 frame by proxy address and used uniform sampling without replacement within each path, in the order given by the CSV, with a base seed of 20261130 plus the zero-based stratum index. The draw allocated 60 places to Transparent wrappers and 10 to Beacon stops. Recorded state checks used Ethereum block 25,290,492. The authors reported the SHA-256 digest of the ordered, lowercased sample keys, separated by newlines without a trailing newline, as `84e5f89b462b89d009a56cbe0d2cfbec7b80213c1ac7e0dff3122f422ea933aa`. The digest is supplied for an authorized comparison with the authors' retained draw.

Path labels in this CSV describe the E9 frame. The earlier frozen population resolver assigned 11,845 records to the Transparent-wrapper path. E9 assigned 11,832. Each result uses its own classification. Rounded frame percentages sum to less than 100 because the seven named strata omit 397 records.

## Verdicts

The audit considered three questions: presence of the nominated path, the authority rule found in deployed-code source (including wrapper forwarding where relevant), and evidence that the nominated address met that rule at the audit block. Source interpretation supplemented earlier measurements. Some classifications used stored wrapper information and some address checks reused getter or role evidence. Support for a path is therefore conditional on the source patterns recognized and the state evidence available. The sample was drawn without reference to the E9 verdict. The resulting audit is an automated source-and-state check, with shared inputs between procedures.

The first six paths nominated an address. A positive finding on all three questions counted as confirmation. Positive evidence against a necessary component counted as refutation. Incomplete cases, including unavailable source or an unresolved gate, remained undetermined. In six records the owner/role label differed from the gate identified in source; the audit assessed the nominated address against the gate it found. One confirmed role case involved authority through role administration, which is an indirect route. A case may satisfy a gate without exclusively controlling it. The ten sampled Beacon-stop records nominated no upstream address; they are counted in the separate final column and are excluded from the six-path accuracy denominators.

The authors attributed eight direct-UUPS refutations and one UUPS-wrapper refutation to missing support for the standard UUPS path in the implementation evidence. The other refutation was a Transparent wrapper whose relevant rule used the managed contract's owner. Four Beacon-stop cases with a gate unresolved by the source reader showed an unsuccessful control observation. This supports the observation that those calls failed under the recorded conditions; the authorization mechanism remained unresolved.

## Interpreting the tables

- `audit_by_path.csv` gives sampling-frame size, frame weight, draw and the mutually exclusive outcomes. The checker displays both confirmed/drawn and confirmed/(confirmed + refuted). For instance, the Transparent-wrapper stratum gives 56/60 and 56/57. Decidability varies across strata. The pooled proportion 112/122 describes classifiable sample records.
- `audit_by_e9.csv` partitions the 150 nominated cases using E9's broad evidence designation. The broad group includes strict PASS, differential failures and structural evidence. It contains 95 confirmed and 20 undetermined records. The nominal Wilson 95% interval of 0.0–3.9% applies to zero refutations among its 95 decidable records. These are pooled descriptive intervals under a binomial working model. They omit unequal sampling probabilities across strata, shared contracts or implementations, possible adjudication errors and uncertainty about the undetermined records.
- `concentration.csv` provides the reported number of addresses needed to account for half of the composite weight, with addresses sorted by aggregate weight in descending order. The first and comparison columns use exactly the same records and weights within a row. E4 N/P/D denotes three groups in the earlier structural classification; this exclusion differs from the nine E9-rejected audit cases. In the wrapper sensitivity, 413 records in the E9 untestable-wrapper category retain their first address. This broad fallback does not identify individual managed-contract owners. Blank distinct-address counts denote unreported values. The audit subset has fewer distinct final than first addresses, while its N50 is unchanged (42 to 42 across the six nominating paths and 33 to 33 among the 112 confirmed records). The restricted and full-population rows answer different questions. The five population scenarios yield ratios from 0.589 to 0.624. The audit-sample rows each yield 1.000.

### Standardising the decidable-case fractions

Pooling individual sampled records gives 112/122 (91.8%). The UUPS direct-owner stratum accounts for 10,091 of 29,791 frame records with a nominee but only 14 of 122 decidable sample records. Its confirmation fraction is 6/14. Weighting each stratum's confirmed/decidable fraction by its share of the six-stratum record frame gives 79.9%. Using each stratum's share of the composite weight gives 81.1%. Total path weights standardise path composition and do not individually weight checked cases within paths. The corresponding nominal normal-approximation half-widths are 8.9 and 8.3 percentage points, respectively. The checker computes them as 1.96 times the square root of the sum over paths of the squared normalised weight times p(1−p)/m, where p is the path's confirmed/decidable fraction and m its decidable count. Plug-in variance is zero for a stratum with an observed 100% fraction; these approximations also omit shared-code dependence and unresolved cases. The standardised results do not identify an unconditional population accuracy rate.

## Run the offline checks

Using Python 3.8 or later, from this directory:

```sh
python3 check_e13.py
```

Expected output includes `112 confirmed, 10 refuted, 28 undetermined, 10 without a nominee`, the two conditional refutation intervals, all seven N50 pairs and the final line `Aggregate checks passed.` The calculations require only the Python standard library.

### Optional reaggregation with retained case files

An author or reviewer who has the seven completed E13 case CSVs and the E9 population inventory can compare them to all three public tables without contacting a service. Using pandas, NumPy and a Parquet reader such as PyArrow, run from this directory:

```sh
python3 reaggregate_e13.py --e9 /path/to/e9_records_v2.parquet --audits /path/to/e13/
```

A CSV export of the same E9 columns is also supported. Keep the seven original audit filenames. The program joins on the frozen proxy key, checks outcome flags and frame membership, recomputes address-grouped weights and N50, and compares the results to the published CSVs. Inputs can use consistent opaque keys across tables. The checker reads only the necessary columns and emits aggregate comparisons. This step requires files held outside the distributed package; the public compilation was checked on the reported aggregates. This utility's arithmetic and joins were tested with synthetic records.
