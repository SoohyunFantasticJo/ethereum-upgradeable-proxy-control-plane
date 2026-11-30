# Offline statistical analyses for the v12 manuscript

This companion regenerates the unresolved-address allocation scenarios, full-population activity tests and regressions, transition table, lineage sensitivity conservative path exclusions and the full-set Figure 7 statistics from the public v11.0 release. The original E5, E6 and E8 analysis scripts are included unchanged. The additional lineage routine implements the transition component of E11 using the 200 sampled histories. These analyses use frozen public records and require no credentials or chain queries.

## Run from this directory

Use Python 3.12 with the five packages in `requirements.txt`. The requirements preserve the versions listed in the v11.0 environment. Installation requires access to a package repository, or a local wheel directory if working offline. Once installed, all commands below run offline.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python prepare_inputs.py
python revision_v12/e5_unresolved_scenarios.py
python revision_v12/e6_stats_recompute.py
python revision_v12/e8_table13.py
python revision_v12/e11_lineage_only.py
python revision_v12/recompute_path_exclusions.py --processed data/processed
python revision_v12/recompute_figure7_full.py
```

## Input provenance and units

The source is the paper's public GitHub replication release [v11.0](https://github.com/SoohyunFantasticJo/ethereum-upgradeable-proxy-control-plane/releases/tag/v11.0). The compressed CSV files in `inputs/` are projections of the listed archived tables. They retain row order, case of addresses, missing observations and numerical precision. The preparation step writes Parquet tables into the paths expected by the scripts. The 690-row transition CSV, sampled lineage Parquet and six stored comparison CSVs are copies of the released files.

| Included input | Rows | Archived source and analytic use |
|---|---:|---|
| risk_metrics | 39,628 | `data/processed/risk_metrics.parquet`. Proxy/controller addresses, proxy/controller types, lifetime direct transaction count, direct activity weight and candidate-composite weight. |
| controllers | 39,628 | `data/processed/controllers.parquet`. Proxy address, recorded resolution path and final address. |
| creation_blocks | 40,853 | `data/processed/creation_blocks.parquet`. Creation address and timestamp. The time conversion preserves UTC instants. |
| a4rv2_proxy_level | 39,628 | `data/revision_analyses/a4rv2_proxy_level.parquet`. Proxy and controller address, controller type and alternative composite weight. Prepared in `outputs/cose/`, the E5 input path. |
| upgrades_population / activity | 200 each | `data/processed/upgrades_population.parquet` and `data/processed/activity.parquet`, restricted to sampled proxy addresses. Upgrade-event count, direct transactions and unique direct callers. The prepared upgrade counts use E8's filename `upgrades.parquet`. |
| transition results | 690 | `data/experiments/exp2_revised_transition_results.csv`. Consecutive events and frozen canonical interface classifications. E8 reconstructs eligibility flags from endpoints and computes rates using these stored interface classifications. |
| sampled lineages | 200 | `data/processed/upgrades_sampled_lineages.parquet`. The E11 lineage key uses ordered implementation addresses. |

## Analyses and expected results

| Command | Population, exclusions and dependence | Expected output |
|---|---|---|
| E5 | Start with 30,704 records with a controller address and 8,924 unresolved UUPS records. Exclude null or non-positive weights for the applicable distribution. Each common-weight run uses the same weight definition for both groups. Uniform and size-proportional scenarios have 200 draws each, seed 42. | `outputs/revision_v12/e5/e5_scenarios.csv`. With baseline composite weights, Gini is 0.5699 under distinct new addresses, 0.7045 under one new address, 0.7046 for assignment to the largest existing address and 0.4338 for greedy assignment to the smallest. |
| E6 regressions | A models governance-category assignment and B models operational EOA assignment. Attributed proxies with complete predictors enter each specification. Model age is measured in months to 11 June 2026 UTC. The cohort model uses 2023 as its reference and groups years through 2020. The covariance estimator clusters by controller address. | `e6_A_regressions.csv` in `outputs/revision_v12/e6/`. Complete-case models use 30,463 records. In age-adjusted Model A, the activity odds ratio is 1.1591 and the UUPS odds ratio is 0.2914. The Beacon coefficient's cluster-robust p-value is 0.6347. |
| E6 activity | Five observed controller types with nonmissing transaction counts. The permutation shuffles category labels across whole controllers (modal label for a mixed controller). Pairwise tests use ten-comparison Bonferroni adjustment. Median intervals resample proxy records or whole controllers within categories. Seed 42, 2,000 permutations and 2,000 bootstrap draws. | `e6_B_kruskal.csv`, `e6_B_posthoc.csv`, `e6_B_median_ci.csv`. Proxy H ≈ 620.59, eta-squared ≈ 0.0201, controller-permutation p ≈ 0.0015. EOA–Safe and Safe–Contract/Other survive adjustment. The Safe median is 75, with controller-bootstrap interval 51–107. |
| E8 | Exclude missing endpoints or equal old/new addresses for design A. Track repeated pairs separately within proxy and among address-changing records. Design B additionally excludes third or later occurrences. Seed 42, 5,000 bootstrap draws, proxy as resampling unit. | `outputs/revision_v12/e8/` contains indicators for each record, two eligibility designs, missing-data comparisons and summary. Of 690 records, 38 are unchanged and one lacks an endpoint. Design A has 651 eligible, 344 assessable and 119 breaking (34.6%). Its missing-ABI bounds are 18.3–65.4%. Mean event count among 307 eligible unassessable records is 16.38. Design B excludes one additional occurrence. |
| E11 lineage check | Map sampled proxies to ordered implementation histories and compare the cluster units for designs A and B. Use 5,000 bootstrap draws, seed 42. The missingness tests compare distributions of event counts per transition and then group-specific medians per lineage. | `outputs/revision_v12/e11/`. The sample has 200 proxy records and 199 distinct histories. Under design A the proxy-cluster 95% interval is 28.6–41.1% and the lineage-cluster interval is 28.4–41.0%. Lineage-level Mann–Whitney p ≈ 0.246. Twenty histories contribute to both missingness groups, so this last test is descriptive. |
| Path exclusions | Hold each record's v11 candidate-composite weight fixed. Keep one weight per attributed proxy. Each calculation compares its first and final address groupings on the same retained records. | Printed counts. Full 30,704 records, 1,320 and 819. Excluding 245 role records gives 1,299 and 803. Excluding all role records, UUPS wrapper hops and beacon stops leaves 29,707 records and gives 1,331 and 819. |
| Figure 7, full attributed set | Read the three compressed CSV inputs for addresses, baseline weights and creation-aligned weights. Join by proxy address, require both grouping keys and all three weights, and sum weights at each address. | `outputs/revision_v12/figure7_full.csv`. First/final counts accounting for half the total are 1,320/819 for baseline MCE, 1,284/796 for direct activity, and 1,329/825 for creation-aligned MCE. Corresponding Gini pairs are 0.5819/0.6307, 0.5855/0.6342 and 0.5811/0.6298. The two validation-restricted pairs in Figure 7(a) come from the reported fixed-block follow-up. |

E6 writes its tables under `outputs/revision_v12/e6/`. Its final step checks recomputed results against the historical CSV tables in `data/experiments/` and `data/tables/`. The age-adjusted odds ratios agree at four reported decimal places. Historical cohort tables assigned the 241 records with missing creation dates to the reference category. The complete-case cohort models exclude them, producing different coefficients. E8 separately compares its record-based tallies with the historical numerical checkpoints. The published 16.21 mean used the larger pooled group of 346 non-assessable or excluded records.

The fixed-block path-validation experiments, E7 population ABI-cache analysis, and E9/E11/E12 analyses conditional on the validation verdict require additional inputs outside this offline companion. No private validation verdicts or candidate-specific findings are distributed here.

The `expected/` directory provides aggregate reference CSVs from the record-based checks. The independent regression table uses the same model and controller-cluster sandwich covariance, calculated separately. Its last field is the largest absolute difference across each reported odds ratio and its interval endpoints compared with the rounded historical table. These comparison files are not inputs to model fitting, testing, resampling or allocation.
