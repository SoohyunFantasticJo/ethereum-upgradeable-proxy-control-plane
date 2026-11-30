"""Calculate the restricted Figure 7 rows locally from the archived final E9 table.

Output has four rows. For each grouping, two cumulative shares bracket the
50-percent crossing. No record keys, individual address weights or labels are exported.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def aggregate(records):
    if records[["proxy_address", "verdict_v2"]].isna().any().any() or records.proxy_address.str.lower().duplicated().any():
        raise ValueError("A unique proxy and its final verdict are required.")
    criteria = {"broader_evidence": ["VERIFIED_STRICT", "VERIFIED", "VERIFIED_STRUCT"],
                "strict_pass": ["VERIFIED_STRICT"]}
    result = []
    for scope, labels in criteria.items():
        selected = records.loc[records.verdict_v2.isin(labels)]
        if selected.empty:
            raise ValueError(f"No records in {scope}")
        for label in ["first_address", "final_address"]:
            available = selected.dropna(subset=[label, "mce_lower_bound"])
            grouped = available.groupby(available[label].str.lower()).mce_lower_bound.sum()
            weights = np.sort(grouped[grouped > 0].to_numpy(dtype=float))[::-1]
            if not len(weights) or not np.isfinite(weights).all():
                raise ValueError(f"No finite positive-weight distribution in {scope}, {label}")
            cumulative = weights.cumsum() / weights.sum()
            crossing = int(np.searchsorted(cumulative, 0.5))
            before = cumulative[crossing - 1] if crossing else 0.0
            result.append([scope, label, len(selected), len(available), len(grouped), crossing + 1,
                           before, cumulative[crossing]])
    return pd.DataFrame(result, columns=["scope", "grouping", "n_records", "n_with_key_and_weight",
                                         "address_count", "n50", "cumulative_share_before",
                                         "cumulative_share_at_n50"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("final_e9", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    cols = ["proxy_address", "verdict_v2", "first_address", "final_address", "mce_lower_bound"]
    frame = pd.read_parquet(args.final_e9, columns=cols)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    aggregate(frame).to_csv(args.output, index=False)
