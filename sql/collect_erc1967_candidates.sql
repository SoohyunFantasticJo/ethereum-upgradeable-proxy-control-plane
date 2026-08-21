-- collect_erc1967_candidates.sql
-- Table 2 row 1: 1,973,215 ERC-1967 event candidates
-- Extracted from bigquery_logs.py
-- Runtime substitutions appear as {placeholders}.

-- ---------- query 1 (fstring) ----------
WITH evt AS (
      SELECT
        address,
        block_number,
        block_timestamp,
        CASE topics[OFFSET(0)]
          WHEN '{TOPICS['Upgraded']}' THEN 'Upgraded'
          WHEN '{TOPICS['AdminChanged']}' THEN 'AdminChanged'
          WHEN '{TOPICS['BeaconUpgraded']}' THEN 'BeaconUpgraded'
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

-- ---------- query 2 (literal) ----------
'
    )
    SELECT
      address,
      ARRAY_AGG(event_type ORDER BY block_number LIMIT 1)[OFFSET(0)] AS first_event_type,
      MIN(block_number)    AS first_block,
      MIN(block_timestamp) AS first_ts,
      COUNT(*)             AS event_count
    FROM evt
    GROUP BY address
