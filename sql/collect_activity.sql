-- collect_activity.sql
-- Table 2 row 2-3: 310,186 with direct activity, 46,811 with >= 10
-- Extracted from bigquery_activity.py
-- Runtime substitutions appear as {placeholders}.

-- ---------- query 1 (fstring) ----------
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

-- ---------- query 2 (literal) ----------
SELECT
      t.to_address                       AS contract_address,
      COUNT(*)                           AS tx_count,
      COUNT(DISTINCT t.from_address)     AS unique_callers,
      MIN(t.block_timestamp)             AS first_seen,
      MAX(t.block_timestamp)             AS last_seen,
      COUNT(DISTINCT DATE(t.block_timestamp)) AS active_days
    FROM `
