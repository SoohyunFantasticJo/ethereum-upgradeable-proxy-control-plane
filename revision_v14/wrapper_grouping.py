"""Reproduce Table 14's four grouping rules using the same positive-weight proxy records.

Each frozen record contributes its full baseline candidate MCE exactly once.
Only numeric aggregates are written. No network access is used.
"""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "revision_v13"))
from address_grouping import read_grouping_data


def concentration(addresses, weights):
    totals = weights.groupby(addresses).sum().sort_values(ascending=False)
    count = len(totals)
    shares = totals.to_numpy(dtype=float) / totals.sum()
    cumulative = np.cumsum(shares)
    return {
        "addresses": count,
        "gini": np.dot(count - 1 - 2 * np.arange(count), shares) / count,
        "hhi": np.dot(shares, shares),
        "n33": int(np.searchsorted(cumulative, 0.33)) + 1,
        "n50": int(np.searchsorted(cumulative, 0.50)) + 1,
        "top20_share_pct": shares[:20].sum() * 100,
    }


def main(inputs, output):
    data = read_grouping_data(inputs)
    path = data["resolution_path"]
    wrapper = path.str.contains(" -> admin:", regex=False) & path.str.contains(" -> owner:", regex=False)
    weights = data["mce_lower_bound"]
    first = data["first"]
    final = data["final"]
    rules = {
        "first_all": first,
        "final_transparent_wrapper_only": first.where(~wrapper, final),
        "final_outside_transparent_wrapper_only": first.where(wrapper, final),
        "final_all": final,
    }
    frame = {
        "proxy_records": len(data),
        "transparent_wrapper_records": int(wrapper.sum()),
        "transparent_wrapper_weight_pct": weights[wrapper].sum() / weights.sum() * 100,
    }
    rows = [{"rule": rule, **frame, **concentration(keys, weights)} for rule, keys in rules.items()]
    output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output, index=False, float_format="%.10f")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=ROOT / "offline_statistics" / "inputs")
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("wrapper_grouping.csv"))
    params = parser.parse_args()
    main(params.inputs, params.output)
