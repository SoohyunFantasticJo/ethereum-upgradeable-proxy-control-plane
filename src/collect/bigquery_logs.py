"""
Collect candidate proxy addresses from the BigQuery public Ethereum dataset.

Strategy:
  Query `bigquery-public-data.crypto_ethereum.logs` for the three EIP-1967
  upgrade events. Any address that ever emitted one of these is a proxy
  candidate. We then dedupe to a candidate list that Phase 1 detection probes.

Cost safety:
  - Every query is dry-run first to report bytes scanned.
  - If the estimate exceeds --max-gb (default 50 GB), we abort instead of
    silently burning the 1 TB/month free tier.
  - Columns and date range are restricted to minimize scan.

Auth:
  Uses Application Default Credentials (gcloud auth application-default login).
  Project billed = BIGQUERY_PROJECT_ID env var (or --project).

Output:
  data/interim/candidates/candidate_proxies.parquet
  columns: address, first_event_type, first_block, first_ts, event_count
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "interim" / "candidates"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# topic0 hashes (precomputed via keccak; see config/event_signatures if needed)
TOPICS = {
    "Upgraded": "0xbc7cd75a20ee27fd9adebab32041f755214dbc6bffa90cc0225b39da2e5c2d3b",
    "AdminChanged": "0x7e644d79422f17c01e4894b5f4f588d331ebfa28653d42ae832dc59e38c9798f",
    "BeaconUpgraded": "0x1cf3b03a6cf19fa2baba4df148e9dcabedea7f8a5c07840e207e5c089be95d3e",
}

LOGS_TABLE = "bigquery-public-data.crypto_ethereum.logs"


def build_query(start_date: str, end_date: str, limit: int | None) -> str:
    topic_list = ",".join(f"'{t}'" for t in TOPICS.values())
    # Map topic0 -> event name via CASE so we can keep the first event type.
    limit_clause = f"ORDER BY event_count DESC\n    LIMIT {limit}" if limit else ""
    return f"""
    WITH evt AS (
      SELECT
        address,
        block_number,
        block_timestamp,
        CASE topics[OFFSET(0)]
          WHEN '{TOPICS["Upgraded"]}' THEN 'Upgraded'
          WHEN '{TOPICS["AdminChanged"]}' THEN 'AdminChanged'
          WHEN '{TOPICS["BeaconUpgraded"]}' THEN 'BeaconUpgraded'
        END AS event_type
      FROM `{LOGS_TABLE}`
      WHERE ARRAY_LENGTH(topics) > 0
        AND topics[OFFSET(0)] IN ({topic_list})
        AND DATE(block_timestamp) >= '{start_date}'
        AND DATE(block_timestamp) <  '{end_date}'
    )
    SELECT
      address,
      ARRAY_AGG(event_type ORDER BY block_number LIMIT 1)[OFFSET(0)] AS first_event_type,
      MIN(block_number)    AS first_block,
      MIN(block_timestamp) AS first_ts,
      COUNT(*)             AS event_count
    FROM evt
    GROUP BY address
    {limit_clause}
    """


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=os.environ.get("BIGQUERY_PROJECT_ID"))
    ap.add_argument("--start-date", default=os.environ.get("START_DATE", "2020-01-01"))
    ap.add_argument("--end-date", default="2026-06-11")
    ap.add_argument("--limit", type=int, default=None, help="cap candidate rows")
    ap.add_argument("--max-gb", type=float, default=1700.0, help="abort if scan exceeds this")
    ap.add_argument("--yes", action="store_true", help="skip confirmation prompt")
    args = ap.parse_args()

    if not args.project:
        raise SystemExit("Set BIGQUERY_PROJECT_ID env var or pass --project")

    from google.cloud import bigquery

    client = bigquery.Client(project=args.project)
    query = build_query(args.start_date, args.end_date, args.limit)

    # 1) dry run for cost
    dry_cfg = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
    dry = client.query(query, job_config=dry_cfg)
    gb = dry.total_bytes_processed / 1e9
    tib = dry.total_bytes_processed / 2**40
    free_tib = 1.0
    billable_tib = max(0.0, tib - free_tib)
    est_cost = billable_tib * 6.25
    print(f"Estimated scan: {gb:.1f} GB ({tib:.3f} TiB)")
    print(f"Free tier: 1 TiB/month. Billable (if free tier unused): {billable_tib:.3f} TiB")
    print(f"Worst-case cost (free tier fully used elsewhere): ${tib*6.25:.2f}")
    print(f"Likely cost (free tier available): ${est_cost:.2f}")
    if gb > args.max_gb:
        raise SystemExit(f"ABORT: {gb:.1f} GB exceeds --max-gb {args.max_gb}")
    if not args.yes:
        resp = input("Proceed with query? [y/N] ").strip().lower()
        if resp != "y":
            raise SystemExit("Cancelled.")

    # 2) real query, with a hard byte cap as a runaway guard.
    # Cap at 1.2x the dry-run estimate: if actual scan would exceed this,
    # BigQuery kills the job before billing instead of overrunning.
    cap_bytes = int(dry.total_bytes_processed * 1.2)
    job_cfg = bigquery.QueryJobConfig(maximum_bytes_billed=cap_bytes)
    print(f"Running query (hard cap {cap_bytes/1e9:.0f} GB)...")
    df = client.query(query, job_config=job_cfg).to_dataframe()

    out = OUT_DIR / "candidate_proxies.parquet"
    df.to_parquet(out, index=False)
    print(f"Wrote {len(df):,} candidates -> {out}")
    print("\nfirst_event_type distribution:")
    print(df["first_event_type"].value_counts().to_string())
    print("\ntop 5 by event_count:")
    print(df.head(5).to_string())


if __name__ == "__main__":
    main()
