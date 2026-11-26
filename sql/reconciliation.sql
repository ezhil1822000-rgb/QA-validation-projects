-- reconciliation.sql (MySQL 8.0+)
-- Source-to-target reconciliation between raw_records and master_records.
-- Simulates FULL OUTER JOIN via LEFT JOIN + UNION ALL + anti-joined RIGHT JOIN
-- and compares values using MySQL's NULL-safe equality operator (<=>).

DROP TABLE IF EXISTS raw_records;
DROP TABLE IF EXISTS master_records;

CREATE TABLE raw_records (
    id INT PRIMARY KEY,
    item_count INT,
    category VARCHAR(50)
);

CREATE TABLE master_records (
    id INT PRIMARY KEY,
    item_count INT,
    category VARCHAR(50)
);

INSERT INTO raw_records (id, item_count, category) VALUES
(101, 5, 'Electronics'),   -- count mismatch
(102, 10, 'Apparel'),      -- aligned
(103, 2, 'Home'),          -- category mismatch
(104, 8, 'Books');         -- raw only

INSERT INTO master_records (id, item_count, category) VALUES
(101, 4, 'Electronics'),
(102, 10, 'Apparel'),
(103, 2, 'Furniture'),
(105, 15, 'Grocery');      -- master only

WITH full_table AS (
    SELECT
        r.id AS raw_id,
        m.id AS master_id,
        COALESCE(r.id, m.id) AS record_id,
        r.item_count AS raw_item_count,
        m.item_count AS master_item_count,
        r.category AS raw_category,
        m.category AS master_category
    FROM raw_records r
    LEFT JOIN master_records m
        ON r.id = m.id

    UNION ALL

    SELECT
        r.id AS raw_id,
        m.id AS master_id,
        COALESCE(r.id, m.id) AS record_id,
        r.item_count AS raw_item_count,
        m.item_count AS master_item_count,
        r.category AS raw_category,
        m.category AS master_category
    FROM raw_records r
    RIGHT JOIN master_records m
        ON r.id = m.id
    WHERE r.id IS NULL
)
SELECT
    record_id,
    raw_item_count,
    master_item_count,
    raw_category,
    master_category,
    CASE
        WHEN master_id IS NULL THEN 'Raw Only'
        WHEN raw_id IS NULL THEN 'Master Only'
        WHEN raw_item_count <=> master_item_count
             AND raw_category <=> master_category THEN 'All Aligned'
        ELSE 'Discrepancy'
    END AS reconciliation_status
FROM full_table
ORDER BY record_id;
