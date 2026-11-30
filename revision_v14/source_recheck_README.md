# Address grouping in the 189-record source/RPC follow-up

This offline comparison uses the published follow-up for one representative proxy per distinct implementation selected by the owner-gating source study. Its own state block was 25,667,393. The separate population call assessment used block 25,290,492. The frozen baseline grouping keys have the original collection's time reference. The weights are the original positive baseline candidate MCE for every selected proxy.

The input selection had 119 Transparent, 67 UUPS and three Beacon records. A rechecked candidate and an address comparison were available for 115, 63 and two, respectively. All 189 matched a baseline record with its two stored grouping keys and weight. For the 180 decidable records, each grouping uses exactly the same records and numerical weights. The Transparent ProxyAdmin-owner row is nested inside the decidable Transparent row. Every decidable UUPS record in this sample carried the source-observed onlyOwner condition. The two Beacon records are descriptive.

Each of the three grouping keys is a temporary integer token. Equal tokens denote the same address across the three columns in this projection. The package omits proxy, contract and caller addresses from this input. The operational-owner field records the archived address-equality result, with a blank cell for undecidable records. In 179 of 180 decidable records, the rechecked upgrade candidate equals the *frozen final* address. The 130 of 180 reported in the operational privilege analysis instead compares the rechecked upgrade candidate with the *operational owner*. Repeating related address queries at a different block checks consistency on selected records; it does not independently establish whether a wrapper can execute a particular upgrade.

From the root of Online Resource 1:

```bash
python revision_v14/source_recheck_grouping.py --output checked_grouping.csv
diff -u revision_v14/source_recheck_grouping.csv checked_grouping.csv
```

The distributed v11.0 GitHub release contains `data/experiments/exp3_independent_address_recheck_189.csv`. To verify the masked projection itself, use the ZIP of the published release with that member:

```bash
python revision_v14/source_recheck_grouping.py --release-zip /path/to/v11_release.zip \
  --projection rebuilt_projection.csv --output rebuilt_grouping.csv
diff -u revision_v14/source_recheck_projection.csv rebuilt_projection.csv
diff -u revision_v14/source_recheck_grouping.csv rebuilt_grouping.csv
```

The code joins on the lowercased proxy identifier with a one-to-one constraint, tokenizes the original first, original final and rechecked candidate keys consistently, and computes the address total before sorting and finding the minimum number needed to reach half of the group's weight. No network or chain access is needed.
