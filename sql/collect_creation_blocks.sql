-- collect_creation_blocks.sql
-- Contract creation blocks
-- Extracted from fetch_creation_blocks.py
-- Runtime substitutions appear as {placeholders}.

-- ---------- query 1 (fstring) ----------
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

-- ---------- query 2 (fstring) ----------
SELECT
          c.address              AS address,
          MIN(c.block_number)    AS creation_block,
          MIN(c.block_timestamp) AS creation_ts
        FROM `{CONTRACTS}` AS c
        INNER JOIN `{temp_table}` AS t
          ON c.address = t.address
        GROUP BY c.address

-- ---------- query 3 (literal) ----------
SELECT
      tr.to_address           AS address,
      MIN(tr.block_number)    AS creation_block,
      MIN(tr.block_timestamp) AS creation_ts
    FROM `

-- ---------- query 4 (literal) ----------
SELECT
          c.address              AS address,
          MIN(c.block_number)    AS creation_block,
          MIN(c.block_timestamp) AS creation_ts
        FROM `
