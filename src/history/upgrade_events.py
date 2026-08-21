"""
Collect upgrade history for Pilot proxies from BigQuery logs.

For each proxy we count Upgraded events and extract the new-implementation
address (topics[1]) over time. This yields:
  - upgrade_count
  - first/last upgrade timestamp -> active span
  - the implementation lineage (for later ABI-diff / MIS components)

This feeds:
  - MIS.upgrade_frequency_percentile (computed downstream in risk_metrics)
  - Table D (upgrade history summary)

We restrict to the Pilot address set via a temp-table JOIN, so the scan is
small and cheap. The other Upgraded events (AdminChanged/BeaconUpgraded) could
be added later; MVP focuses on Upgraded(address).
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LOGS_TABLE = "bigquery-public-data.crypto_ethereum.logs"
UPGRADED_TOPIC = "0xbc7cd75a20ee27fd9adebab32041f755214dbc6bffa90cc0225b39da2e5c2d3b"


def build_query(temp_table: str, start_date: str, end_date: str) -> str:
    # topics[1] holds the new implementation (indexed address), 32-byte padded.
    # Use SAFE_OFFSET so events lacking an indexed impl yield NULL, not an error.
    return f"""
    SELECT
      l.address AS proxy_address,
      COUNT(*)  AS upgrade_count,
      MIN(l.block_timestamp) AS first_upgrade_ts,
      MAX(l.block_timestamp) AS last_upgrade_ts,
      ARRAY_AGG(
        STRUCT(l.block_number AS block_number,
               l.block_timestamp AS ts,
               CASE WHEN l.topics[SAFE_OFFSET(1)] IS NOT NULL
                    THEN CONCAT('0x', SUBSTR(l.topics[SAFE_OFFSET(1)], 27))
                    ELSE NULL END AS new_impl)
        ORDER BY l.block_number
      ) AS lineage
    FROM `{LOGS_TABLE}` AS l
    INNER JOIN `{temp_table}` AS p
      ON l.address = p.address
    WHERE l.topics[SAFE_OFFSET(0)] = '{UPGRADED_TOPIC}'
      AND DATE(l.block_timestamp) >= '{start_date}'
      AND DATE(l.block_timestamp) <  '{end_date}'
    GROUP BY l.address
    """


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=os.environ.get("BIGQUERY_PROJECT_ID"))
    ap.add_argument("--start-date", default=os.environ.get("START_DATE", "2020-01-01"))
    ap.add_argument("--end-date", default="2026-06-11")
    ap.add_argument("--pilot", default=str(ROOT / "data" / "pilot_proxies.csv"))
    ap.add_argument("--full", action="store_true",
                    help="use full candidate set (same scan cost, broader coverage)")
    ap.add_argument("--max-gb", type=float, default=1700.0)
    ap.add_argument("--dry-run-only", action="store_true")
    ap.add_argument("--yes", action="store_true")
    args = ap.parse_args()

    if not args.project:
        raise SystemExit("Set BIGQUERY_PROJECT_ID env var or pass --project")

    import pandas as pd
    from google.cloud import bigquery

    client = bigquery.Client(project=args.project)

    if args.full:
        cand_path = ROOT / "data" / "interim" / "candidates" / "candidate_proxies.parquet"
        pilot = pd.read_parquet(cand_path, columns=["address"]).copy()
        print("Using FULL candidate set (scan cost identical to pilot)")
    else:
        pilot = pd.read_csv(args.pilot)[["address"]].copy()
    pilot["address"] = pilot["address"].str.lower()
    pilot = pilot.drop_duplicates()
    print(f"Proxies for upgrade history: {len(pilot):,}")

    ds = f"{args.project}.tmp_dapp"
    client.create_dataset(bigquery.Dataset(ds), exists_ok=True)
    temp = f"{ds}.pilot_upgrades"
    client.load_table_from_dataframe(
        pilot, temp,
        job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE"),
    ).result()

    query = build_query(temp, args.start_date, args.end_date)

    dry = client.query(query, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False))
    gb = dry.total_bytes_processed / 1e9
    tib = dry.total_bytes_processed / 2**40
    print(f"Estimated scan: {gb:.1f} GB ({tib:.3f} TiB)")
    print(f"Worst-case cost: ${tib*6.25:.2f}")
    if args.dry_run_only:
        return
    if gb > args.max_gb:
        raise SystemExit(f"ABORT: {gb:.1f} GB exceeds --max-gb {args.max_gb}")
    if not args.yes and input("Proceed? [y/N] ").strip().lower() != "y":
        raise SystemExit("Cancelled.")

    cap = int(dry.total_bytes_processed * 1.2)
    print(f"Running (cap {cap/1e9:.0f} GB)...")
    df = client.query(query, job_config=bigquery.QueryJobConfig(maximum_bytes_billed=cap)).to_dataframe()

    # derive simple fields; lineage kept as-is for later ABI work
    df["proxy_address"] = df["proxy_address"].str.lower()
    out = OUT_DIR / "upgrades.parquet"
    df.to_parquet(out, index=False)
    print(f"Wrote {len(df):,} proxies with upgrade history -> {out}")
    print("\nupgrade_count distribution:")
    print(df["upgrade_count"].describe().to_string())
    print(f"\nproxies upgraded >=2 times: {(df.upgrade_count>=2).sum():,}")
    print(f"proxies upgraded >=5 times: {(df.upgrade_count>=5).sum():,}")


if __name__ == "__main__":
    main()
