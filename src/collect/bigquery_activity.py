"""
Measure on-chain activity for candidate proxy addresses using the BigQuery
public Ethereum `transactions` table.

Approach:
  1. Load the candidate address list (from Phase 1) into a temporary BigQuery
     table in the user's project. IN-listing ~2M addresses in SQL would blow up
     the query; a JOIN against an uploaded table is the correct pattern.
  2. Aggregate external transactions sent TO each candidate:
       tx_count, unique_callers, first_seen, last_seen, active_days.
  3. Write activity.parquet.

Cost:
  transactions is ~3.46 TB, no clustering, partitioned by block_timestamp(DAY).
  We read only to_address/from_address/block_timestamp and restrict the date
  range, but a full-period scan still reads a large fraction. Dry-run reports
  exact bytes before charging; a maximum_bytes_billed cap guards against runaway.

Limitation:
  External transactions only (to_address). Internal calls (contract->contract)
  are missed; this is recorded as a limitation and can be supplemented later
  with the traces table for a robustness check.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAND_PATH = ROOT / "data" / "interim" / "candidates" / "candidate_proxies.parquet"
OUT_DIR = ROOT / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TX_TABLE = "bigquery-public-data.crypto_ethereum.transactions"


def build_query(temp_table: str, start_date: str, end_date: str) -> str:
    return f"""
    SELECT
      t.to_address                       AS contract_address,
      COUNT(*)                           AS tx_count,
      COUNT(DISTINCT t.from_address)     AS unique_callers,
      MIN(t.block_timestamp)             AS first_seen,
      MAX(t.block_timestamp)             AS last_seen,
      COUNT(DISTINCT DATE(t.block_timestamp)) AS active_days
    FROM `{TX_TABLE}` AS t
    INNER JOIN `{temp_table}` AS c
      ON t.to_address = c.address
    WHERE DATE(t.block_timestamp) >= '{start_date}'
      AND DATE(t.block_timestamp) <  '{end_date}'
    GROUP BY t.to_address
    """


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=os.environ.get("BIGQUERY_PROJECT_ID"))
    ap.add_argument("--start-date", default=os.environ.get("START_DATE", "2020-01-01"))
    ap.add_argument("--end-date", default="2026-06-11")
    ap.add_argument("--candidates", default=str(CAND_PATH))
    ap.add_argument("--max-gb", type=float, default=3600.0, help="abort if scan exceeds this")
    ap.add_argument("--dry-run-only", action="store_true", help="estimate cost and stop")
    ap.add_argument("--yes", action="store_true")
    args = ap.parse_args()

    if not args.project:
        raise SystemExit("Set BIGQUERY_PROJECT_ID env var or pass --project")

    import pandas as pd
    from google.cloud import bigquery

    client = bigquery.Client(project=args.project)

    # 1) load candidate addresses into a temp table (lowercased to match BQ data)
    cand = pd.read_parquet(args.candidates, columns=["address"])
    cand["address"] = cand["address"].str.lower()
    cand = cand.drop_duplicates()
    print(f"Loaded {len(cand):,} unique candidate addresses")

    dataset_id = f"{args.project}.tmp_dapp"
    client.create_dataset(bigquery.Dataset(dataset_id), exists_ok=True)
    temp_table = f"{dataset_id}.candidates"
    job = client.load_table_from_dataframe(
        cand,
        temp_table,
        job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE"),
    )
    job.result()
    print(f"Uploaded candidates -> {temp_table}")

    query = build_query(temp_table, args.start_date, args.end_date)

    # 2) dry run
    dry = client.query(query, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False))
    gb = dry.total_bytes_processed / 1e9
    tib = dry.total_bytes_processed / 2**40
    print(f"\nEstimated scan: {gb:.1f} GB ({tib:.3f} TiB)")
    print(f"Worst-case cost (no free tier left): ${tib*6.25:.2f}")
    if args.dry_run_only:
        return
    if gb > args.max_gb:
        raise SystemExit(f"ABORT: {gb:.1f} GB exceeds --max-gb {args.max_gb}")
    if not args.yes:
        if input("Proceed with query? [y/N] ").strip().lower() != "y":
            raise SystemExit("Cancelled.")

    # 3) real query with runaway cap
    cap = int(dry.total_bytes_processed * 1.2)
    print(f"Running query (hard cap {cap/1e9:.0f} GB)...")
    df = client.query(query, job_config=bigquery.QueryJobConfig(maximum_bytes_billed=cap)).to_dataframe()

    out = OUT_DIR / "activity.parquet"
    df.to_parquet(out, index=False)
    print(f"Wrote {len(df):,} rows -> {out}")
    print(f"\nactive candidates (received >=1 tx): {len(df):,} / {len(cand):,} "
          f"({len(df)/len(cand):.1%})")
    print("\ntx_count distribution:")
    print(df["tx_count"].describe().to_string())


if __name__ == "__main__":
    main()
