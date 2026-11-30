"""Recompute transition intervals and missingness using E11's implementation-history key."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

DATA = Path("data/processed")
INDICATORS = Path("outputs/revision_v12/e8/e8_transition_indicators.csv")
OUT = Path("outputs/revision_v12/e11")
SEED, BOOTSTRAPS = 42, 5000


def lineage_key(history):
    if isinstance(history, (list, np.ndarray)):
        return str([step.get("new_impl") if isinstance(step, dict) else step for step in history])
    return str(history)


def bootstrap(records, unit):
    grouped = records.groupby(unit)["breaking"].agg(["sum", "count"])
    numer, denom = grouped["sum"].to_numpy(), grouped["count"].to_numpy()
    rng = np.random.default_rng(SEED)
    indices = rng.integers(0, len(grouped), size=(BOOTSTRAPS, len(grouped)))
    sim = numer[indices].sum(axis=1) / denom[indices].sum(axis=1)
    lower, upper = np.percentile(sim, [2.5, 97.5])
    return len(grouped), numer.sum() / denom.sum(), lower, upper


def main():
    events = pd.read_csv(INDICATORS)
    histories = pd.read_parquet(DATA / "upgrades_sampled_lineages.parquet", columns=["proxy_address", "lineage"])
    metadata = pd.read_parquet(DATA / "upgrades.parquet", columns=["proxy_address", "upgrade_count"])
    for table in (events, histories, metadata):
        table["proxy_address"] = table["proxy_address"].str.lower()
    histories["lineage_key"] = histories["lineage"].map(lineage_key)
    data = events.merge(histories[["proxy_address", "lineage_key"]], on="proxy_address", validate="many_to_one")
    data = data.merge(metadata, on="proxy_address", validate="many_to_one")
    if len(data) != len(events) or data[["lineage_key", "upgrade_count"]].isna().any().any():
        raise ValueError("Incomplete mapping of transition sample to lineages or upgrade counts.")
    print(f"{data.proxy_address.nunique()} proxies, {data.lineage_key.nunique()} distinct histories")
    eligible = data.loc[~(data["missing_endpoint"] | data["same_impl"])]
    output = []
    for name, subset in (("A", eligible), ("B", eligible.loc[~eligible["repeated_pair"]])):
        for unit in ("proxy_address", "lineage_key"):
            n, p, lower, upper = bootstrap(subset.loc[subset["assessable"]], unit)
            output.append(dict(design=name, cluster=unit, assessable_clusters=n,
                               rate=p, lower=lower, upper=upper))
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(output).to_csv(OUT / "e11_lineage_intervals.csv", index=False)
    assess = eligible.loc[eligible["assessable"]]
    missing = eligible.loc[eligible["abi_unavailable"]]
    al = assess.groupby("lineage_key")["upgrade_count"].median()
    ml = missing.groupby("lineage_key")["upgrade_count"].median()
    p_events = mannwhitneyu(assess["upgrade_count"], missing["upgrade_count"], alternative="two-sided").pvalue
    p_lineages = mannwhitneyu(al, ml, alternative="two-sided").pvalue
    pd.DataFrame([dict(transition_MWU=p_events, lineage_MWU=p_lineages, assessable_lineages=len(al),
                       unassessable_lineages=len(ml), overlapping_lineages=len(al.index.intersection(ml.index)))]).to_csv(
        OUT / "e11_abi_missingness.csv", index=False
    )
    print(pd.DataFrame(output).to_string(index=False))
    print(f"Transition p={p_events:.5g}, lineage p={p_lineages:.5g}, lineages common to both groups={len(al.index.intersection(ml.index))}")


if __name__ == "__main__":
    main()
