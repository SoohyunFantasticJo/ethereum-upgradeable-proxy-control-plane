Consecutive transitions, eligibility and Figure 6

The public v11.0 Git tag contains the three frozen inputs used to recompute the revised transition table. On a system with pandas, NumPy, SciPy and pyarrow, run the supplied adapters from their directory. Replace RELEASE with the root of the unpacked v11.0 artifact.

    python recompute_table_transitions.py RELEASE table13_results
    python ../figure_sources/make_figures.py --output regenerated_figures

The first command reads data/transitions_690.csv, data/processed/upgrades_sampled_lineages.parquet and data/processed/activity.parquet. It writes the record-level exclusion flags, estimates and two-design bootstrap results. Both grouping rules use 5,000 percentile draws with seed 42. Expect 119/344 (34.6%) versus 119/343 (34.7%). For the primary design, the proxy-cluster interval is 28.6–41.1% and the ordered-history-cluster interval is 28.4–41.0%. The data contain 200 sampled proxy keys and 199 distinct ordered histories. The 307 eligible, ABI-unassessable pairs have mean event count 16.38. The second command regenerates all manuscript figures in PDF, including fig6_upgrade_history.pdf with its original and two-verified-step series (Matplotlib, pandas and NumPy).

To run the original author-supplied E8 module, place data/experiments/exp2_revised_transition_results.csv (equivalent to data/transitions_690.csv) at outputs/final/exp2_revised_transition_results.csv. For E8 only, data/processed/upgrades_population.parquet has the required proxy_address and upgrade_count columns and can also be read as data/processed/upgrades.parquet. Set paths in a disposable working copy. From its root, run python revision_v12/e8_table13.py. E11’s regression branch additionally requires the v12 record-level E9 verdict file. The independent transition adapter above runs the transition portion directly from v11.0 inputs.

E7 full population ABI sensitivity

In the v11.0 release the history routine is src/history/abi_diff.py (selectors_from_abi). The Beacon-specific source path is src/analysis/analysis_beacon_alignment_recompute.py (ext_funcs and pair_break). The E7 docstring uses the internal working filename cose_a4_recompute_v2.py for the latter.

The author-side reconstruction command is python /path/to/history_reanalysis/e7_nonview_abi.py, run from a study checkout with the following input layout.
- data/processed/mis_components.parquet, risk_metrics.parquet and creation_blocks.parquet are provided under their release names.
- The E7 input data/processed/upgrades.parquet is the full nested history table. The public release splits it into data/processed/upgrades_population.parquet (one record per proxy) and data/processed/upgrade_events_population_long.parquet (proxy_address, seq, block_number, new_impl). Rebuilding the lineage column requires sorting each proxy’s event rows by seq, constructing the ordered list of block_number/new_impl records, and left-joining that list to the proxy table. Do not substitute the 200-record sampled history file or the population summary alone.
- outputs/cose/a4_beacon_reference_intervals.csv and outputs/cose/a4rv2_proxy_level.parquet correspond to files of the same basenames in data/revision_analyses/.
- The complete historical ABI cache, with one <address>_abi.json file per requested implementation under data/raw/etherscan_abi/, is required in addition to these files. This cache is outside the public v11.0 artifact. The E7 script treats an absent cache file as unavailable, so running it on an incomplete cache cannot establish reproduction. With the authors’ archived inputs, the reported check is 3,610/7,364 under all functions, 3,319/7,364 under the non-view rule, with all-function flags matching the stored baseline.
