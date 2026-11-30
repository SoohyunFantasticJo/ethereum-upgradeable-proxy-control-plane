"""Compare the two non-view classification rules on the same 100 archived ABI pairs."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

from recompute_frozen_pairs import function_sets

HERE = Path(__file__).resolve().parent
CLASSES = ("ADDITION_ONLY", "NO_CHANGE", "SIGNATURE_CHANGED", "FUNCTION_REMOVED")
BREAK_CLASSES = {"SIGNATURE_CHANGED", "FUNCTION_REMOVED"}


def project(archive):
    def read_rows(name):
        return list(csv.DictReader(io.StringIO(archive.read("manifests/" + name).decode())))
    evidence = read_rows("exp2_evidence_index.csv")
    manifest = read_rows("exp2_prompt_assisted_manifest.csv")
    labels = {row["transition_id"]: row for row in manifest}
    evidence_ids = {row["transition_id"] for row in evidence}
    if len(evidence_ids) != len(evidence) or len(labels) != len(manifest) or set(labels) != evidence_ids:
        raise ValueError("The evidence set and the labels do not align one to one")
    counts = Counter()
    for row in evidence:
        record = labels[row["transition_id"]]
        if any(record[key].lower() != row[key].lower() for key in ("proxy_address", "impl_old", "impl_new")):
            raise ValueError("Inconsistent endpoint or record identity")
        sets = []
        for side in ("old", "new"):
            raw = archive.read(f"frozen_evidence/abi_pairs_100/{row['transition_id']}/{side}_abi.json")
            if hashlib.sha256(raw).hexdigest() != row[side + "_abi_sha256"]:
                raise ValueError("Frozen ABI digest mismatch")
            sets.append(function_sets(json.loads(raw)))
        (old, old_nv), (new, new_nv) = sets
        if not old or not new or record["pipeline_class"] not in CLASSES:
            raise ValueError("Missing function set or unsupported transition class")
        disappears = bool(old_nv - new)
        retained_as_readonly = bool((old_nv & new) - new_nv)
        counts[record["pipeline_class"], int(disappears), int(retained_as_readonly)] += 1
    return [dict(panel_b_class=label, old_nonview_absent_new=removed,
                 retained_as_readonly=demoted, pairs=n)
            for (label, removed, demoted), n in sorted(counts.items())]


def summarize(cells):
    table = Counter()
    labels = Counter()
    demotions = 0
    for row in cells:
        n = int(row["pairs"])
        label = row["panel_b_class"]
        a = bool(int(row["old_nonview_absent_new"]))
        b = label in BREAK_CLASSES
        labels[label] += n
        table[a, b] += n
        if not a and b and int(row["retained_as_readonly"]):
            demotions += n
    if set(labels) != set(CLASSES) or any(n != 25 for n in labels.values()):
        raise ValueError("The balanced archived panel has 25 records per class")
    return dict(pairs=sum(table.values()), both_flagged=table[True, True], neither_flagged=table[False, False],
                only_table_13a_nonview=table[True, False], only_table_13b_legacy=table[False, True],
                table_13a_nonview=table[True, True] + table[True, False],
                table_13b_legacy=table[True, True] + table[False, True],
                panel_b_only_with_retained_readonly_selector=demotions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--archive", type=Path)
    source.add_argument("--projection", type=Path, default=HERE / "panel_crosswalk_cells.csv")
    parser.add_argument("--write-projection", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.archive:
        with zipfile.ZipFile(args.archive) as archive:
            cells = project(archive)
    else:
        with args.projection.open() as handle:
            cells = list(csv.DictReader(handle))
    if args.write_projection:
        with args.write_projection.open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(cells[0]))
            writer.writeheader()
            writer.writerows(cells)
    payload = json.dumps(summarize(cells), indent=2) + "\n"
    if args.output:
        args.output.write_text(payload)
    print(payload, end="")
