"""Collect contract-creation blocks from BigQuery for lineage and deployment-age analyses."""

import os, argparse
import pandas as pd
from pathlib import Path
from google.cloud import bigquery

ROOT = Path(".")
OUT  = ROOT / "data" / "processed" / "creation_blocks.parquet"
CONTRACTS = "bigquery-public-data.crypto_ethereum.contracts"
TRACES    = "bigquery-public-data.crypto_ethereum.traces"

def build_query(temp_table, use_traces=False):
    if not use_traces:
        # contracts table: address, block_number, block_timestamp
        return f"""
        SELECT
          c.address              AS address,
          MIN(c.block_number)    AS creation_block,
          MIN(c.block_timestamp) AS creation_ts
        FROM `{CONTRACTS}` AS c
        INNER JOIN `{temp_table}` AS t
          ON c.address = t.address
        GROUP BY c.address
        """
    # Processing step.
    return f"""
    SELECT
      tr.to_address           AS address,
      MIN(tr.block_number)    AS creation_block,
      MIN(tr.block_timestamp) AS creation_ts
    FROM `{TRACES}` AS tr
    INNER JOIN `{temp_table}` AS t
      ON tr.to_address = t.address
    WHERE tr.trace_type = 'create'
      AND tr.status = 1
    GROUP BY tr.to_address
    """

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=os.environ.get("BIGQUERY_PROJECT_ID"))
    ap.add_argument("--max-gb", type=float, default=200.0)
    ap.add_argument("--confirm", action="store_true")
    ap.add_argument("--use-traces", action="store_true",
                    help="contracts  traces Usage (more expensive)")
    args = ap.parse_args()

    if not args.project:
        raise SystemExit("BIGQUERY_PROJECT_ID   --project ")

    client = bigquery.Client(project=args.project)

    # load target addresses
    prx = pd.read_parquet("data/processed/proxies.parquet")
    addrs = pd.DataFrame({"address": prx["proxy_address"].str.lower().unique()})
    print(f" : {len(addrs):,}")

    # Processing step.
    ds_id = f"{args.project}.tmp_cpr"
    try:
        client.get_dataset(ds_id)
    except Exception:
        ds = bigquery.Dataset(ds_id)
        ds.location = "US"
        client.create_dataset(ds)
        print(f" : {ds_id}")

    tmp = f"{ds_id}.proxy_addrs"
    job = client.load_table_from_dataframe(
        addrs, tmp,
        job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE"))
    job.result()
    print(f" table : {tmp}")

    q = build_query(tmp, args.use_traces)

    # dry run
    dry = client.query(q, job_config=bigquery.QueryJobConfig(dry_run=True))
    gb = dry.total_bytes_processed / 1024**3
    usd = gb / 1024 * 5.0
    print(f"\n : {gb:.1f} GB ( ${usd:.2f})")

    if gb > args.max_gb:
        print(f"upper bound {args.max_gb} GB  — ")
        return
    if not args.confirm:
        print(" --confirm ")
        return

    cfg = bigquery.QueryJobConfig(
        maximum_bytes_billed=int(args.max_gb * 1024**3))
    df = client.query(q, job_config=cfg).to_dataframe()
    print(f"\nresults: {len(df):,} rows")
    print(f": {len(df)/len(addrs)*100:.1f}%")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(f": {OUT}")

    print("\n:")
    print(df.head().to_string())

    # Processing step.
    df["creation_year"] = pd.to_datetime(df["creation_ts"]).dt.year
    print("\n  :")
    print(df["creation_year"].value_counts().sort_index().to_string())

if __name__ == "__main__":
    main()
