"""Create the public-data layouts expected by E5, E6, E8 and the path audit."""
from pathlib import Path
import shutil

import pandas as pd

BASE = Path(__file__).resolve().parent
INPUTS = BASE / "inputs"
PROCESSED = BASE / "data/processed"
COSE = BASE / "outputs/cose"

TABLES = {
    "risk_metrics": (PROCESSED, "risk_metrics", 39628),
    "creation_blocks": (PROCESSED, "creation_blocks", 40853),
    "controllers": (PROCESSED, "controllers", 39628),
    "a4rv2_proxy_level": (COSE, "a4rv2_proxy_level", 39628),
    "upgrades_population": (PROCESSED, "upgrades", 200),
    "activity": (PROCESSED, "activity", 200),
}


def main():
    for source, (directory, target, expected_rows) in TABLES.items():
        records = pd.read_csv(INPUTS / f"{source}.csv.gz", float_precision="round_trip")
        if len(records) != expected_rows:
            raise ValueError(f"Unexpected row count for {source}: {len(records)}")
        if source == "creation_blocks":
            records["creation_ts"] = pd.to_datetime(records["creation_ts"], utc=True)
        directory.mkdir(parents=True, exist_ok=True)
        destination = directory / f"{target}.parquet"
        records.to_parquet(destination, index=False, engine="pyarrow")
        print(f"{destination.relative_to(BASE)}  {len(records):,} rows")
    name = "upgrades_sampled_lineages.parquet"
    shutil.copyfile(INPUTS / name, PROCESSED / name)


if __name__ == "__main__":
    main()
