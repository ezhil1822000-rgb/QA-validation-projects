# SQL Window Functions & Reconciliation Validation Report

## 1. Validation Scope & Environment
* **Target Database & Table:** `qa_validation.survey_data_messy`
* **SQL Engine:** MySQL 8.x (read-only validation queries)
* **SQL Deliverable:** `sql/windows_function.sql` (Queries 1–6)
* **Source Baseline (`data/survey_data_messy.csv`):**
  * **Total raw rows:** `155`
  * **Unique `respondent_id`s:** `150` (`R1001`–`R1150`)
  * **Duplicate `respondent_id` rows:** `5` (`R1015`, `R1017`, `R1076`, `R1099`, `R1132`)
  * **Rows with non-null `purchase_amount`:** `134` (`21` rows have `NULL` `purchase_amount`)
  * **Rows with non-null `region`, `purchase_amount`, and `response_date`:** `107`

---

## 2. Validation Summary Matrix (Queries 1–6)

| Check ID | Query / Check Name | Window / SQL Pattern | Expected Control Metric | Observed MySQL Result | Independent Verification | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **SQL-01** | Regional Purchase Ranking | `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()` partitioned by `region` | `107` rows (`region` and `purchase_amount` non-null) | `107` rows returned; ties share `rnk`/`dense_rnk` while `row_num` increments sequentially | Excel multi-column non-blank filter (`region` + `purchase_amount`) = `107` rows | **PASS** |
| **SQL-02** | Duplicate Audit Report | `ROW_NUMBER() OVER (PARTITION BY respondent_id ...)` with `dup_num > 1` | `5` extra duplicate rows | `5` rows (`R1015`, `R1017`, `R1076`, `R1099`, `R1132`) | Excel `COUNTIF` + `UNIQUE()` on `respondent_id` = `5` duplicate IDs | **PASS** |
| **SQL-03** | Clean Deduplicated Dataset | `ROW_NUMBER() OVER (PARTITION BY respondent_id ...)` with `dup_num = 1` | `150` canonical rows (`155 - 5`) | `150` unique respondent rows returned | Control reconciliation: `155` total rows − `5` duplicates = `150` rows | **PASS** |
| **SQL-04** | Sequential Purchase Audit (`West`) | `LAG()` and `LEAD()` ordered by `response_date, respondent_id` | `27` non-null `West` rows; first row `prev` & `delta` = `NULL` | `27` rows; `R1019` (`2441.72`) has `prev = NULL`, `next = 1932.23`, `delta = NULL` | CSV/Excel filter `region = 'West'` & non-null `purchase_amount` = `27` rows | **PASS** |
| **SQL-05** | Cumulative Regional Spend Progression | `SUM(purchase_amount) OVER (PARTITION BY region ORDER BY ...)` vs. un-ordered `SUM() OVER` | `107` rows; `East` running total reaches `72111.44` | `107` rows; `East` steps from `3280.18` to `72111.44` (`region_total_spend`) | Regional `SUMIFS` across non-null regions = `282094.07` (`East` = `72111.44`) | **PASS** |
| **SQL-06** | Regional Source-vs-Target Drift Reconciliation | `ROW_NUMBER()` CTE + conditional `SUM(CASE WHEN rn = 1 ...)` by `COALESCE(region, 'MISSING')` | `134` source rows → `130` target rows (`row_drift = 4`); `spend_drift = 9105.16` | `134` source rows, `130` target rows, `row_drift = 4`; `347325.11` → `338219.95` (`spend_drift = 9105.16`) | Hand sum of the 4 non-null duplicate rows = `9105.16`; `134 - 4 = 130` | **PASS** |

---

## 3. Regional Source-vs-Target Drift Breakdown (Query 6)

| `region_group` | `source_rows` | `target_rows` | `row_drift` | `source_spend` | `target_spend` | `spend_drift` | Duplicate IDs Accounted For |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `East` | 24 | 24 | 0 | 72,111.44 | 72,111.44 | 0.00 | None |
| `MISSING` | 27 | 26 | 1 | 65,231.04 | 61,903.79 | 3,327.25 | `R1076` (`3,327.25`) |
| `North` | 33 | 32 | 1 | 85,538.57 | 84,276.01 | 1,262.56 | `R1099` (`1,262.56`) |
| `South` | 23 | 23 | 0 | 59,901.56 | 59,901.56 | 0.00 | `R1017` excluded (`purchase_amount` is `NULL` in both copies) |
| `West` | 27 | 25 | 2 | 64,542.50 | 60,027.15 | 4,515.35 | `R1015` (`2,732.83`) + `R1132` (`1,782.52`) |
| **Total** | **134** | **130** | **4** | **347,325.11** | **338,219.95** | **9,105.16** | **4 non-null duplicate rows reconciled** |

---

## 4. Defect & Anomaly Findings
1. **Duplicate Ingestion Records (`5` rows):** Five `respondent_id`s (`R1015`, `R1017`, `R1076`, `R1099`, `R1132`) appear twice in `survey_data_messy` with identical attributes across both copies. Deterministic deduplication (`ORDER BY response_date DESC, purchase_amount DESC, satisfaction_score DESC`) cleanly isolates all `5` extra records (`dup_num > 1`) and retains `150` canonical rows (`dup_num = 1`).
2. **Row Drift (`4`) vs. Duplicate Count (`5`) Reconciliation:** Query 6 filters `WHERE purchase_amount IS NOT NULL` (`134` source rows). Because duplicate respondent `R1017` (`South`) has `NULL` `purchase_amount` in both copies, neither copy enters Query 6, leaving `4` non-null duplicate rows whose amounts (`2,732.83 + 1,262.56 + 3,327.25 + 1,782.52`) equal the exact `9,105.16` `spend_drift`.
3. **Missing `region` Values (`27` non-null spend rows):** `27` rows with valid `purchase_amount` values have `NULL` `region` (`65,231.04` raw spend). Grouping with `COALESCE(region, 'MISSING')` prevents silent exclusion during financial reconciliation and isolates the `R1076` (`3,327.25`) duplicate drift inside the `MISSING` bucket.