# Measured ABI coverage and selector-rule sensitivities

All outputs contain counts or descriptive statistics. Use pandas, pyarrow, NumPy and SciPy for the Parquet routines. The selected-pair check uses only the Python standard library and the accompanying Keccak implementation from the v11.0 replication artifact. Run commands from this directory. V11.zip denotes the original public replication_artifact_v11_github.zip.

## History coverage

    python history_coverage.py --from-projection history_coverage_input.csv --output history_coverage.csv
    python history_coverage.py --archive V11.zip --write-projection rebuilt_input.csv --output rebuilt_coverage.csv

The bundled projection counts legacy-scored records by event-count tier, direct-proxy or Beacon origin, recorded implementation count, number lacking a verified ABI, and all-function flag. The second command recreates it from the full archived history population and frozen MIS-component table. Each direct-event record and one proxy record per shared Beacon enters the unique-weighted frame. The original inclusion rule requires at least one subsequent step after a nonempty function set has been observed. An unavailable later ABI cannot produce a positive flag. It can still allow a zero under that rule.

n_impls counts implementation entries after consecutive identical addresses have been collapsed. n_unverified_impls counts entries within the same sequence for which ABI retrieval returned no verified ABI. Among 7,364 legacy-scored histories, 466 had just one verified implementation entry. All 466 had zero observed flags. Excluding these yields 3,610/6,898 (52.33%) with an all-function loss. Using the authors’ published non-view numerator yields 3,319/6,898 (48.12%). A verified ABI can have no externally callable functions, so 6,898 is an upper limit on the number with at least one comparison of two nonempty function sets. Both percentages are one-step exclusion sensitivities. The histories can still have gaps. The anonymized projection supports exact recalculation of the all-function counts, while the historical non-view numerator comes from the authors’ full E7 analysis.

## Histories with an opportunity to compare two callable interfaces

The bound uses two independent pieces of information about the historical observations. In the released history code, the transition counter advances on *every* later step after the first nonempty set of ABI functions. Its value is therefore the number of sequence entries strictly after that first callable interface. For all 7,364 legacy-scored histories the reconstructed sequence length matches its frozen counter. Every original positive proves at least one pair of nonempty function sets.

An original negative also proves that a comparison was possible if (i) every implementation step in the frozen history returned a verified ABI, and (ii) at least one strictly later implementation had a callable function in the frozen local-cache evidence. Two sources supply positive evidence of callability. SHA-256-verified endpoints from the 100 archived pairs show an ABI function directly. The public privilege-domain table lists ABI-declared function names obtained with the same per-implementation cache; the placeholder `__proxy_upgrade__` is excluded. An empty domain table or an implementation absent from either source gives no evidence about callability. Neither source is used to infer a negative. Historical verification alone does not establish that an ABI contains a callable function.

The 3,610 original positives and 2,698 disjoint witnessed negatives (2,653 direct histories and 45 deduplicated beacon histories) give at least 6,308 comparable histories. There are 466 definite one-step exclusions and 590 histories whose status remains unresolved by these rules. Thus the number with a comparable pair is at most 6,898. The all-function flag fraction among comparable histories is between 52.33% and 57.23%. Holding the reported full-study non-view numerator of 3,319 fixed gives 48.12% to 52.62%. These are coverage ranges, not confidence intervals or claims of sharpness. A tighter denominator would require more evidence about the unresolved histories. The raw ABI cache is still needed to replicate the full-study non-view numerator.

From this directory replay the anonymous count-based projection and compare its JSON against the shipped output. To rebuild the cells, use the public v11.0 GitHub release and the scientific Python dependencies listed above.

    python paired_opportunity.py --output /tmp/paired_opportunity.json
    cmp paired_opportunity.json /tmp/paired_opportunity.json
    python paired_opportunity.py --archive V11.zip --write-projection /tmp/paired_opportunity_cells.csv

The CSV groups histories by source type, original flag, verified-step count, completeness of verification and presence of a later callable witness. It contains no identifiers. A positive later witness alone does not qualify a negative history if any step lacks a verified ABI.

## Two rule comparisons using archived raw evidence

    python recompute_frozen_pairs.py V11.zip frozen_pairs_100.csv
    python recompute_covered_scores.py V11.zip covered_direct_scores.json

Both programs verify SHA-256 digests before using the original ABI pairs. A removed selector is a four-byte Ethereum Keccak digest present in the old function selection and absent from the whole new interface. The non-view rule excludes old view, pure and legacy constant=true functions. Each rule uses all functions from the new ABI.

The 100-pair panel was deliberately balanced across four previously assigned transition classes, with 25 per class. Under the all-function and non-view rules there were 56 and 49 flagged pairs, respectively. The selected pairs represented 75 proxy records, of which 46 and 40 had at least one flag among the selected pairs. These proportions summarize this panel only.

The two non-view rules in Table 13 have different targets. Panel A tests whether an old non-view selector is absent from the complete new ABI. Panel B combines the published non-view FUNCTION_REMOVED and SIGNATURE_CHANGED labels. On the same 100 pairs, 49 are positive under both, 50 are negative under both, zero are positive only under A, and one is positive only under B. The latter retains an old non-view selector as read-only. Recompute the Panel A flags from the 200 digest-verified endpoint files and compare them with the deterministic pipeline classes in the frozen manifest. Only the `pipeline_class` column is used; model predictions never enter this crosswalk.

    python panel_crosswalk.py --output /tmp/panel_crosswalk.json
    cmp panel_crosswalk.json /tmp/panel_crosswalk.json
    python panel_crosswalk.py --archive V11.zip --write-projection /tmp/panel_crosswalk_cells.csv

The first command reads the shipped anonymous cross-tabulation cells; the second reconstructs them directly from the paired raw evidence. The four original classes were assigned 25 sample entries each, so the 49/100 and 50/100 counts are a within-panel definition check.

For the complete direct-history sensitivity, the 100 pairs provide verified ABIs for 190 distinct implementation addresses. Search the full direct-event frame for records with at least two implementation entries, a reconstructed sequence length equal to the frozen MIS component, and a nonempty function set available from this panel for every step. Join the baseline aligned score and other score ingredients. All 71 qualifying records join successfully. They use 45 implementation addresses across 23 distinct ordered implementation sequences. Repeated sequences enter once per proxy record. There are 86 adjacent comparisons. All-function and non-view rules flag 50 and 14 comparisons, respectively, and 46 and 12 records with at least one flag. This is an ABI-availability-selected cohort.

Using the same aligned frequency, transparency, other record-level scores and activity weights, 34 of 71 MIS values change, as do seven CSW and MCE values. The maximum absolute discrepancy from the stored aligned all-function scores is zero for MIS, CSW and MCE. Forty-two records have a candidate controller address. Twenty-seven of those forty-two change MIS, and none changes its composite weight. The 39 controller-address totals and their ranks therefore remain identical. This calculation concerns only activity contributed by the selected records. Full-population MIS changes and within-list rank movements require the full E7 output.

## Export aggregate results from retained author outputs

    python export_e7_aggregates.py /path/to/outputs/revision_v12/e7 full_e7_counts.json

e7_history_level.parquet provides the exact number of histories with at least one comparison between nonempty function sets, the number with none, both flag numerators, and the available-comparison numerator/denominator under both rules. e7_proxy_level.parquet provides score changes and complete-population controller-rank statistics. If only e7_summary.json is supplied, the exporter recovers population comparison counts and summary rank/score effects. The summary by itself does not record how many histories had an actual two-ABI comparison. The exporter computes only the sections supported by the supplied files and emits aggregate values without addresses or per-record signals.
