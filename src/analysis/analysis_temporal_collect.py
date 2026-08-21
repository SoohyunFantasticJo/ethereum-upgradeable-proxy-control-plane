"""Collect recent activity windows and Beacon events from BigQuery, with dry-run cost estimation."""
import argparse
import os
import sys
from pathlib import Path

import pandas as pd
from google.cloud import bigquery

DATA = Path("data/processed")
OUT = Path("outputs/cose")
OUT.mkdir(parents=True, exist_ok=True)

OBS_END = "2026-06-11"
TOPIC_BEACON_UPGRADED = (
    "0x1cf3b03a6cf19fa2baba4df148e9dcabedea7f8a5c07840e207e5c089be95d3e")
TOPIC_UPGRADED = (
    "0xbc7cd75a20ee27fd9adebab32041f755214dbc6bffa90cc0225b39da2e5c2d3b")


def targets_cte(table=None, sample=None, name="targets"):
    """  CTE. table  ,   ."""
    if table:
        return f"{name} AS (SELECT LOWER(address) AS address FROM `{table}`)"
    arr = ",".join(f"'{a}'" for a in sample)
    return f"{name} AS (SELECT addr AS address FROM UNNEST([{arr}]) AS addr)"


def q_activity_windows(tcte):
    return f"""
WITH {tcte},
tx AS (
  SELECT LOWER(to_address) AS address, block_timestamp
  FROM `bigquery-public-data.crypto_ethereum.transactions`
  WHERE to_address IS NOT NULL
    AND DATE(block_timestamp) BETWEEN
        DATE_SUB(DATE('{OBS_END}'), INTERVAL 365 DAY) AND DATE('{OBS_END}')
    AND LOWER(to_address) IN (SELECT address FROM targets)
)
SELECT
  address,
  COUNTIF(DATE(block_timestamp) >= DATE_SUB(DATE('{OBS_END}'), INTERVAL 30 DAY)) AS tx_30d,
  COUNTIF(DATE(block_timestamp) >= DATE_SUB(DATE('{OBS_END}'), INTERVAL 90 DAY)) AS tx_90d,
  COUNT(*) AS tx_365d
FROM tx GROUP BY address
"""


def q_activity_callers(tcte):
    return f"""
WITH {tcte},
tx AS (
  SELECT LOWER(to_address) AS address, LOWER(from_address) AS caller, block_timestamp
  FROM `bigquery-public-data.crypto_ethereum.transactions`
  WHERE to_address IS NOT NULL
    AND DATE(block_timestamp) BETWEEN
        DATE_SUB(DATE('{OBS_END}'), INTERVAL 365 DAY) AND DATE('{OBS_END}')
    AND LOWER(to_address) IN (SELECT address FROM targets)
)
SELECT
  address,
  COUNT(DISTINCT IF(DATE(block_timestamp) >=
    DATE_SUB(DATE('{OBS_END}'), INTERVAL 30 DAY), caller, NULL)) AS callers_30d,
  COUNT(DISTINCT IF(DATE(block_timestamp) >=
    DATE_SUB(DATE('{OBS_END}'), INTERVAL 90 DAY), caller, NULL)) AS callers_90d,
  COUNT(DISTINCT caller) AS callers_365d
FROM tx GROUP BY address
"""


def q_beacon_events(tcte):
    return f"""
WITH {tcte}
SELECT
  LOWER(address) AS proxy_address,
  block_number, block_timestamp, transaction_hash, log_index,
  CONCAT('0x', SUBSTR(topics[OFFSET(1)], 27)) AS beacon_address
FROM `bigquery-public-data.crypto_ethereum.logs`
WHERE topics[SAFE_OFFSET(0)] = '{TOPIC_BEACON_UPGRADED}'
  AND ARRAY_LENGTH(topics) >= 2
  AND LOWER(address) IN (SELECT address FROM targets)
ORDER BY proxy_address, block_number, log_index
"""


def q_beacon_impl(tcte):
    return f"""
WITH {tcte}
SELECT
  LOWER(address) AS beacon_address,
  block_number, block_timestamp, transaction_hash, log_index,
  CONCAT('0x', SUBSTR(topics[OFFSET(1)], 27)) AS new_implementation
FROM `bigquery-public-data.crypto_ethereum.logs`
WHERE topics[SAFE_OFFSET(0)] = '{TOPIC_UPGRADED}'
  AND ARRAY_LENGTH(topics) >= 2
  AND LOWER(address) IN (SELECT address FROM targets)
ORDER BY beacon_address, block_number, log_index
"""



def q_beacon_all(ptcte, btcte):
    """proxy BeaconUpgraded beacon Upgraded    """
    return f"""
WITH {ptcte},
{btcte.replace("targets AS", "beacons AS")}
SELECT
  'proxy_beacon_ref' AS event_kind,
  LOWER(address) AS subject_address,
  block_number, block_timestamp, transaction_hash, log_index,
  CONCAT('0x', SUBSTR(topics[OFFSET(1)], 27)) AS target_address
FROM `bigquery-public-data.crypto_ethereum.logs`
WHERE topics[SAFE_OFFSET(0)] = '{TOPIC_BEACON_UPGRADED}'
  AND ARRAY_LENGTH(topics) >= 2
  AND DATE(block_timestamp) BETWEEN DATE('2020-01-01') AND DATE('{OBS_END}')
  AND LOWER(address) IN (SELECT address FROM targets)

UNION ALL

SELECT
  'beacon_impl_upgrade' AS event_kind,
  LOWER(address) AS subject_address,
  block_number, block_timestamp, transaction_hash, log_index,
  CONCAT('0x', SUBSTR(topics[OFFSET(1)], 27)) AS target_address
FROM `bigquery-public-data.crypto_ethereum.logs`
WHERE topics[SAFE_OFFSET(0)] = '{TOPIC_UPGRADED}'
  AND ARRAY_LENGTH(topics) >= 2
  AND DATE(block_timestamp) BETWEEN DATE('2020-01-01') AND DATE('{OBS_END}')
  AND LOWER(address) IN (SELECT address FROM beacons)

ORDER BY event_kind, subject_address, block_number, log_index
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", choices=["a3", "a4"], default=None)
    ap.add_argument("--project",
                    default=os.environ.get("BIGQUERY_PROJECT_ID")
                    or os.environ.get("GCP_PROJECT"))
    ap.add_argument("--dataset", default="tmp_cpr")
    ap.add_argument("--sample", type=int, default=50,
                    help="dry-run       ")
    args = ap.parse_args()

    if not args.project:
        print("[] BIGQUERY_PROJECT_ID  --project ", file=sys.stderr)
        sys.exit(2)
    print(f"project: {args.project}   dataset: {args.dataset}")

    client = bigquery.Client(project=args.project)
    ds_ref = f"{args.project}.{args.dataset}"

    risk = pd.read_parquet(DATA / "risk_metrics.parquet")
    addrs = pd.DataFrame({"address": risk["proxy_address"].str.lower().unique()})
    upg = pd.read_parquet(DATA / "upgrades.parquet")
    bdf = pd.DataFrame({"address": upg["via_beacon"].dropna().str.lower().unique()})
    print(f"proxies {len(addrs):,}  beacon {len(bdf):,}")

    addr_table = f"{ds_ref}.cose_target_proxies"
    beacon_table = f"{ds_ref}.cose_target_beacons"

    if args.dry_run:
        # Processing step.
        sa = list(addrs["address"].head(args.sample))
        sb = list(bdf["address"].head(min(args.sample, len(bdf))))
        pt = targets_cte(sample=sa)
        bt = targets_cte(sample=sb)
        print(f"\n(dry-run:  {len(sa)}  . "
              f"      )")
    else:
        try:
            client.create_dataset(bigquery.Dataset(ds_ref), exists_ok=True)
        except Exception as e:
            print(f"  dataset: {e}")
        for df, tbl in [(addrs, addr_table), (bdf, beacon_table)]:
            job = client.load_table_from_dataframe(
                df, tbl,
                job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE"))
            job.result()
            print(f"  : {tbl} ({len(df):,})")
        pt = targets_cte(table=addr_table)
        bt = targets_cte(table=beacon_table)

    jobs = []
    if args.only in (None, "a3"):
        jobs += [("a3_activity_windows", q_activity_windows(pt)),
                 ("a3_activity_callers", q_activity_callers(pt))]
    if args.only in (None, "a4"):
        jobs += [("a4_beacon_all", q_beacon_all(pt, bt))]

    print("\n===   ===")
    total = 0.0
    for name, sql in jobs:
        cfg = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
        try:
            job = client.query(sql, job_config=cfg)
            gb = job.total_bytes_processed / 1024**3
            total += gb
            print(f"  {name:26s} {gb:9.2f} GB   ${gb/1024*5:.3f}")
        except Exception as e:
            print(f"  {name:26s} ")
            print(f"      {str(e)[:400]}")

    print(f"\n   {total:.2f} GB    ${total/1024*5:.2f}")

    if args.dry_run:
        print("\n[dry-run] : --dry-run ")
        return

    print("\n===  ===")
    for name, sql in jobs:
        print(f"\n{name} ...")
        df = client.query(sql).to_dataframe()
        p = OUT / f"{name}.parquet"
        df.to_parquet(p, index=False)
        print(f"  {len(df):,} -> {p}")
    print("\n")


if __name__ == "__main__":
    main()
