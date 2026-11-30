"""Regenerate the full-set Figure 7 statistics from public v11 proxy records."""
from pathlib import Path

import numpy as np
import pandas as pd

def main():
    inputs = Path("inputs")
    ctrl = pd.read_csv(inputs / "controllers.csv.gz",
                       usecols=["proxy_address", "resolution_path", "controller_address"])
    risk = pd.read_csv(inputs / "risk_metrics.csv.gz", float_precision="round_trip",
                       usecols=["proxy_address", "exposure_base", "mce_lower_bound"])
    aligned = pd.read_csv(inputs / "a4rv2_proxy_level.csv.gz", float_precision="round_trip",
                          usecols=["proxy_address", "mce_after"])
    for table in (ctrl, risk, aligned):
        table["proxy_address"] = table["proxy_address"].str.lower()
    records = ctrl.loc[ctrl["controller_address"].notna()].copy()
    records = records.merge(risk, on="proxy_address", validate="one_to_one", how="left")
    records = records.merge(aligned, on="proxy_address", validate="one_to_one", how="left")
    pattern = r"(?:beacon|admin|uups-owner|uups-admin-role|owner):(0x[0-9a-fA-F]{40})"
    records["first"] = records["resolution_path"].str.extract(pattern, expand=False).str.lower()
    records["final"] = records["controller_address"].str.lower()
    weights = ["mce_lower_bound", "exposure_base", "mce_after"]
    if records[["first", "final", *weights]].isna().any().any():
        raise ValueError("Each attributed record must have both addresses and all three weights.")
    output = []
    for weight in weights:
        for grouping in ["first", "final"]:
            totals = records.groupby(grouping)[weight].sum()
            values = np.sort(totals[totals > 0].to_numpy(dtype=float))
            n = len(values)
            gini = (2 * np.arange(1, n + 1) - n - 1) @ values / (n * values.sum())
            n50 = int(np.searchsorted(np.cumsum(values[::-1]), values.sum()/2) + 1)
            output.append([weight, grouping, n, gini, n50])
    result = pd.DataFrame(output, columns=["weight", "address_grouping", "address_count", "gini", "n50"])
    destination = Path("outputs/revision_v12/figure7_full.csv")
    destination.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(destination, index=False)
    print(result.to_string(index=False))

if __name__ == "__main__":
    main()
