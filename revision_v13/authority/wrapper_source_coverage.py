"""Count subjects in the verified implementation index that are also Transparent wrappers."""
import argparse
import csv
import gzip
import io
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

SUPPLEMENT = Path(__file__).resolve().parents[2]
INDEX = "data/gating_source_subset/index.csv"
WRAPPER = re.compile(r"-> admin:(0x[0-9a-fA-F]{40}) -> owner:")


def coverage(controllers, release):
    wrappers = Counter()
    with gzip.open(controllers, "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            match = WRAPPER.search(row["resolution_path"])
            if match and row["controller_address"]:
                wrappers[match[1].lower()] += 1
    with ZipFile(release) as archive, archive.open(INDEX) as src, io.TextIOWrapper(src) as text:
        subjects = {row["implementation"].lower() for row in csv.DictReader(text)}
    matched = wrappers.keys() & subjects
    return {
        "indexed_implementations": len(subjects),
        "transparent_wrapper_records": sum(wrappers.values()),
        "distinct_transparent_wrappers": len(wrappers),
        "indexed_transparent_wrappers": len(matched),
        "records_with_indexed_transparent_wrapper": sum(wrappers[key] for key in matched),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v11-zip", type=Path, required=True)
    parser.add_argument("--controllers", type=Path,
                        default=SUPPLEMENT / "offline_statistics/inputs/controllers.csv.gz")
    args = parser.parse_args()
    print(json.dumps(coverage(args.controllers, args.v11_zip), indent=2))
