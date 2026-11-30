"""Check the published E13 aggregate tables; no third-party dependencies."""

import csv
from math import sqrt
from pathlib import Path
from statistics import NormalDist

DATA = Path(__file__).resolve().parent
OUTCOMES = ("drawn", "confirmed", "refuted", "undetermined")


def read_rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def wilson(successes, trials):
    z = NormalDist().inv_cdf(0.975)
    p = successes / trials
    denom = 1 + z * z / trials
    centre = (p + z * z / (2 * trials)) / denom
    margin = z * sqrt((p * (1 - p) + z * z / (4 * trials)) / trials) / denom
    return max(0, centre - margin), min(1, centre + margin)


def proportion(successes, trials):
    lo, hi = wilson(successes, trials)
    return f"{successes}/{trials} = {100 * successes / trials:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]"


def sums(rows):
    return tuple(sum(int(row[col]) for row in rows) for col in OUTCOMES)


def main():
    paths = read_rows("audit_by_path.csv")
    groups = read_rows("audit_by_e9.csv")
    concentration = read_rows("concentration.csv")
    for row in paths + groups:
        drawn, confirmed, refuted, undetermined = (int(row[k]) for k in OUTCOMES)
        no_nominee = int(row.get("no_upstream_nominee", 0))
        check(min(drawn, confirmed, refuted, undetermined, no_nominee) >= 0,
              "Invalid negative count")
        check(drawn == confirmed + refuted + undetermined + no_nominee,
              f"Outcome totals disagree for {row}")

    nominated = [row for row in paths if row["path"] != "beacon_stop"]
    frame_count = sum(int(row["frame_records"]) for row in paths)
    check(frame_count == 30307, "Unexpected seven-path sampling frame")
    check(sum(int(row["drawn"]) for row in paths) == 160, "Unexpected sample size")
    check(sum(int(row["no_upstream_nominee"]) for row in paths) == 10,
          "Unexpected number without an upstream nominee")
    check(sums(nominated) == sums(groups) == (150, 112, 10, 28),
          "Nominating-path and E9-group margins disagree")
    print("Path: confirmed / drawn; confirmed / decided (nominal 95% Wilson interval, %)")
    for row in nominated:
        c, r, n = (int(row[k]) for k in ("confirmed", "refuted", "drawn"))
        print(f"  {row['path']}: {proportion(c, n)}; {proportion(c, c + r)}")
    print("  beacon_stop: 10 had no upstream nominee")
    for key, expected_pct in (("frame_records", 79.9), ("frame_weight_pct", 81.1)):
        total = sum(float(row[key]) for row in nominated)
        average, variance = 0.0, 0.0
        for row in nominated:
            confirmed = int(row["confirmed"])
            decided = confirmed + int(row["refuted"])
            proportion_confirmed = confirmed / decided
            share = float(row[key]) / total
            average += share * proportion_confirmed
            variance += share ** 2 * proportion_confirmed * (1 - proportion_confirmed) / decided
        check(round(100 * average, 1) == expected_pct, f"Unexpected standardisation for {key}")
        print(f"Confirmed / decided, standardised by {key}: {100 * average:.1f}%"
              f" (nominal normal half-width {196 * sqrt(variance):.1f} percentage points)")
    for row in groups:
        r, c = (int(row[k]) for k in ("refuted", "confirmed"))
        print(f"{row['e9_group']}: refuted / decided {proportion(r, r + c)}")
    print("E13 sample: 112 confirmed, 10 refuted, 28 undetermined, 10 without a nominee")
    print("Concentration: N50 first, comparison, ratio (from reported integer counts)")
    by_name = {row["analysis"]: row for row in concentration}
    for row in concentration:
        first, comparison, n = (int(row[k]) for k in ("n50_first", "n50_comparison", "records"))
        for count, key in ((first, "first_address_count"), (comparison, "comparison_address_count")):
            addresses = int(row[key]) if row[key] else n
            check(1 <= count <= addresses <= n, f"Invalid concentration count: {row['analysis']}")
        print(f"  {row['analysis']}: {first}, {comparison}, {comparison / first:.3f}")
    check(int(by_name['full']['records']) - frame_count == 397,
          "Unexpected number outside the seven-path frame")
    for name, n in (("audit_nominated", sums(nominated)[0]), ("audit_confirmed", sums(nominated)[1])):
        check(int(by_name[name]["records"]) == n, f"Inconsistent {name} denominator")
    print("Aggregate checks passed.")


if __name__ == "__main__":
    main()
