"""Recompute the v12 consecutive-transition table from the public v11.0 release."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

parser = argparse.ArgumentParser()
parser.add_argument("release_root", type=Path, help="Unpacked v11.0 replication artifact")
parser.add_argument("output", type=Path, help="Directory for indicators and numerical results")
args = parser.parse_args()
data = args.release_root / "data"
args.output.mkdir(parents=True, exist_ok=True)

events = pd.read_csv(data / "transitions_690.csv").sort_values(
    ["proxy_address", "transition_idx"]
).reset_index(drop=True)
events["proxy_address"] = events["proxy_address"].str.lower()
old, new = (events[key].str.lower() for key in ("impl_old", "impl_new"))
endpoints = old.str.fullmatch(r"0x[0-9a-f]{40}", na=False) & new.str.fullmatch(
    r"0x[0-9a-f]{40}", na=False
)
events["missing_endpoint"] = ~endpoints
events["same_impl"] = endpoints & old.eq(new)
real = endpoints & ~events["same_impl"]
events["ordered_pair"] = old + ">" + new
events["pair_occurrence"] = pd.Series(pd.NA, index=events.index, dtype="Int64")
occurrence = events.loc[real].groupby(["proxy_address", "ordered_pair"]).cumcount() + 1
events.loc[real, "pair_occurrence"] = occurrence
events["third_or_later"] = events["pair_occurrence"].gt(2).fillna(False)
label = events["change_type_fixed"]
events["abi_unavailable"] = label.str.startswith("ABI_UNAVAILABLE") | label.eq("ABI_UNPARSEABLE")
events["breaking"] = label.isin(["FUNCTION_REMOVED", "SIGNATURE_CHANGED"])
events["assessable"] = events["breaking"] | label.isin(["NO_CHANGE", "ADDITION_ONLY"])
assert (real == (events["assessable"] | events["abi_unavailable"])).all()

sample = pd.read_parquet(data / "processed" / "upgrades_sampled_lineages.parquet",
                         columns=["proxy_address", "lineage", "upgrade_count"])
sample["proxy_address"] = sample["proxy_address"].str.lower()
sample["lineage_key"] = sample["lineage"].map(lambda steps: str([s["new_impl"] for s in steps]))
events = events.merge(sample.drop(columns="lineage"), on="proxy_address", how="left", validate="many_to_one")
assert events["lineage_key"].notna().all()
activity = pd.read_parquet(data / "processed" / "activity.parquet",
                           columns=["contract_address", "tx_count", "unique_callers"])
activity["proxy_address"] = activity["contract_address"].str.lower()
activity = activity.drop_duplicates("proxy_address")
events = events.merge(activity.drop(columns="contract_address"), on="proxy_address",
                      how="left", validate="many_to_one")
events.to_csv(args.output / "transition_indicators.csv", index=False)


def interval(frame, cluster):
    by_cluster = frame.groupby(cluster)["breaking"].agg(["sum", "count"]).to_numpy()
    n = len(by_cluster)
    indices = np.random.default_rng(42).integers(0, n, size=(5000, n))
    totals = by_cluster[indices].sum(axis=1)
    return 100 * np.percentile(totals[:, 0] / totals[:, 1], [2.5, 97.5])


eligible = ~(events["missing_endpoint"] | events["same_impl"])
rows = []
for design, keep in [("all_real_occurrences", eligible),
                     ("max_two", eligible & ~events["third_or_later"])]:
    assess = events[keep & events["assessable"]]
    n_eligible, n_assess = int(keep.sum()), len(assess)
    n_breaking = int(assess["breaking"].sum())
    n_missing = n_eligible - n_assess
    by_proxy = interval(assess, "proxy_address")
    by_lineage = interval(assess, "lineage_key")
    rows.append({
        "design": design, "eligible": n_eligible, "abi_unavailable": n_missing,
        "assessable": n_assess, "breaking": n_breaking,
        "breaking_pct": 100 * n_breaking / n_assess,
        "proxy_ci_lo": by_proxy[0], "proxy_ci_hi": by_proxy[1],
        "history_ci_lo": by_lineage[0], "history_ci_hi": by_lineage[1],
        "missing_lower_pct": 100 * n_breaking / n_eligible,
        "missing_upper_pct": 100 * (n_breaking + n_missing) / n_eligible,
    })
table = pd.DataFrame(rows)
table.to_csv(args.output / "transition_table.csv", index=False)
print(table.round(2).to_string(index=False))

a = events[eligible & events["assessable"]]
u = events[eligible & events["abi_unavailable"]]
out = pd.DataFrame([
    {"group": name, "n": len(frame), "mean_events": frame["upgrade_count"].mean(),
     "median_tx": frame["tx_count"].median(), "median_callers": frame["unique_callers"].median()}
    for name, frame in (("assessable", a), ("eligible_unassessable", u),
                        ("all_nonassessable_including_exclusions", events[~events["assessable"]]))
])
out.to_csv(args.output / "availability_groups.csv", index=False)
print(out.round(2).to_string(index=False))
print("proxy keys and ordered histories:", events["proxy_address"].nunique(), events["lineage_key"].nunique())
print("histories in both availability groups:", len(set(a["lineage_key"]) & set(u["lineage_key"])))
print("Mann–Whitney p for event counts, transition unit:",
      mannwhitneyu(a["upgrade_count"], u["upgrade_count"], alternative="two-sided").pvalue)
print("Mann–Whitney p for event counts, history-group median unit:",
      mannwhitneyu(a.groupby("lineage_key")["upgrade_count"].median(),
                   u.groupby("lineage_key")["upgrade_count"].median(), alternative="two-sided").pvalue)
