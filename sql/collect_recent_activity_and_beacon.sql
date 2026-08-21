-- collect_recent_activity_and_beacon.sql
-- Revision: 30/90/365-day windows; beacon reference intervals
-- Extracted from cose_stage3_bq.py
-- Runtime substitutions appear as {placeholders}.

-- ---------- query 1 (fstring) ----------
{name} AS (SELECT addr AS address FROM UNNEST([{arr}]) AS addr)

-- ---------- query 2 (fstring) ----------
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

-- ---------- query 3 (fstring) ----------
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

-- ---------- query 4 (fstring) ----------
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

-- ---------- query 5 (fstring) ----------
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

-- ---------- query 6 (fstring) ----------
WITH {ptcte},
{btcte.replace('targets AS', 'beacons AS')}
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

-- ---------- query 7 (fstring) ----------
{name} AS (SELECT LOWER(address) AS address FROM `{table}`)

-- ---------- query 8 (literal) ----------
AS (SELECT addr AS address FROM UNNEST([

-- ---------- query 9 (literal) ----------
,
tx AS (
  SELECT LOWER(to_address) AS address, block_timestamp
  FROM `bigquery-public-data.crypto_ethereum.transactions`
  WHERE to_address IS NOT NULL
    AND DATE(block_timestamp) BETWEEN
        DATE_SUB(DATE('

-- ---------- query 10 (literal) ----------
')
    AND LOWER(to_address) IN (SELECT address FROM targets)
)
SELECT
  address,
  COUNTIF(DATE(block_timestamp) >= DATE_SUB(DATE('

-- ---------- query 11 (literal) ----------
,
tx AS (
  SELECT LOWER(to_address) AS address, LOWER(from_address) AS caller, block_timestamp
  FROM `bigquery-public-data.crypto_ethereum.transactions`
  WHERE to_address IS NOT NULL
    AND DATE(block_timestamp) BETWEEN
        DATE_SUB(DATE('

-- ---------- query 12 (literal) ----------
')
    AND LOWER(to_address) IN (SELECT address FROM targets)
)
SELECT
  address,
  COUNT(DISTINCT IF(DATE(block_timestamp) >=
    DATE_SUB(DATE('

-- ---------- query 13 (literal) ----------
SELECT
  LOWER(address) AS proxy_address,
  block_number, block_timestamp, transaction_hash, log_index,
  CONCAT('0x', SUBSTR(topics[OFFSET(1)], 27)) AS beacon_address
FROM `bigquery-public-data.crypto_ethereum.logs`
WHERE topics[SAFE_OFFSET(0)] = '

-- ---------- query 14 (literal) ----------
'
  AND ARRAY_LENGTH(topics) >= 2
  AND LOWER(address) IN (SELECT address FROM targets)
ORDER BY proxy_address, block_number, log_index

-- ---------- query 15 (literal) ----------
SELECT
  LOWER(address) AS beacon_address,
  block_number, block_timestamp, transaction_hash, log_index,
  CONCAT('0x', SUBSTR(topics[OFFSET(1)], 27)) AS new_implementation
FROM `bigquery-public-data.crypto_ethereum.logs`
WHERE topics[SAFE_OFFSET(0)] = '

-- ---------- query 16 (literal) ----------
'
  AND ARRAY_LENGTH(topics) >= 2
  AND LOWER(address) IN (SELECT address FROM targets)
ORDER BY beacon_address, block_number, log_index

-- ---------- query 17 (literal) ----------
SELECT
  'proxy_beacon_ref' AS event_kind,
  LOWER(address) AS subject_address,
  block_number, block_timestamp, transaction_hash, log_index,
  CONCAT('0x', SUBSTR(topics[OFFSET(1)], 27)) AS target_address
FROM `bigquery-public-data.crypto_ethereum.logs`
WHERE topics[SAFE_OFFSET(0)] = '

-- ---------- query 18 (literal) ----------
')
  AND LOWER(address) IN (SELECT address FROM targets)

UNION ALL

SELECT
  'beacon_impl_upgrade' AS event_kind,
  LOWER(address) AS subject_address,
  block_number, block_timestamp, transaction_hash, log_index,
  CONCAT('0x', SUBSTR(topics[OFFSET(1)], 27)) AS target_address
FROM `bigquery-public-data.crypto_ethereum.logs`
WHERE topics[SAFE_OFFSET(0)] = '

-- ---------- query 19 (literal) ----------
')
  AND LOWER(address) IN (SELECT address FROM beacons)

ORDER BY event_kind, subject_address, block_number, log_index

-- ---------- query 20 (literal) ----------
AS (SELECT LOWER(address) AS address FROM `
