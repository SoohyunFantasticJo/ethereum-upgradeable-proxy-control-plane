-- collect_upgrade_events.sql
-- Upgraded / AdminChanged / BeaconUpgraded event history
-- Extracted from upgrade_events.py
-- Runtime substitutions appear as {placeholders}.

-- ---------- query 1 (fstring) ----------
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

-- ---------- query 2 (literal) ----------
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
    FROM `
