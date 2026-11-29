# Final Defect List

## Dataset 1: `data/survey_validation_dataset.csv`

Checked against `config/rules.json` (`run_config_validation()`)

- **Schema & Control Total:**
  - Method: `=COUNTA($A$2:$A$304)` and exact header match across `$A$1:$I$1`.
  - Result: 0 missing headers (all 9 required columns present); 303 total data rows.
- **Age Bounds (`18 <= age <= 100`, inclusive):**
  - Method: `=IF(OR($C2="", $C2<18, $C2>100), "FAIL", "PASS")` and `=COUNTIF($J$2:$J$304, "FAIL")`.
  - Defects: 6 failed rows (297 rows passed pre-dedup) across 5 unique IDs: `1023, 1089, 1211, 1212, 1213` (Note: `1089` appears twice).
- **Region Domain (`North`, `South`, `East`, `West` — case-sensitive):**
  - Method: `=IF(ISNUMBER(MATCH(TRUE, EXACT($D2, {"North","South","East","West"}), 0)), "PASS", "FAIL")` and `=COUNTIF($K$2:$K$304, "FAIL")`.
  - Defects: 2 failed rows (`1061, 1096`).
- **Combined Rule Failures (Age OR Region):**
  - Method: `=IF(OR($J2="FAIL", $K2="FAIL"), "FAIL", "PASS")` deduplicated by `respondent_id`.
  - Defects: 8 failed rows across 7 unique IDs (`1023, 1061, 1089, 1096, 1211, 1212, 1213`).
- **Out-of-Scope Anomalies (Sanity Sweep / Spec Limits):**
  - `gender`: Unchecked; dropdown contains invalid values (`M`, `9`, `femle`).
  - `income_bracket`: Unchecked; no out-of-domain values observed in dropdown.
  - `satisfaction_q1`: Unchecked; contains scores `> 5` and blanks.
  - `satisfaction_q2`: Unchecked; contains blanks.
  - `satisfaction_q3`: Unchecked; contains negative scores.
  - `total_score`: Unchecked; contains values `> 15` and rows where `total_score <> SUM(satisfaction_q1:satisfaction_q3)`.

## Dataset 2: `data/survey_data_messy.csv`

Checked against Layer 3 (`validate_csv()`)

- **Primary Key Duplicates (`respondent_id` uniqueness):**
  - Method: `=COUNTIF($A$2:$A$156, $A2)>1`
  - Defects: 5 extra duplicate rows across 5 unique IDs: `R1015, R1017, R1076, R1099, R1132`.
- **Null Audit (Across all 9 columns, N = 155 rows):**
  - Method: `=COUNTBLANK($A$2:$A$156)` and `=ROUND((COUNTBLANK($A$2:$A$156)/ROWS($A$2:$A$156))*100, 2)` applied across `$A$2:$I$156`:
    - `respondent_id` (Col A): 0 (0.00%)
    - `region` (Col B): 32 (20.65%)
    - `age_group` (Col C): 6 (3.87%)
    - `product` (Col D): 0 (0.00%)
    - `satisfaction_score` (Col E): 29 (18.71%)
    - `nps_score` (Col F): 11 (7.10%)
    - `purchase_amount` (Col G): 21 (13.55%)
    - `channel` (Col H): 26 (16.77%)
    - `response_date` (Col I): 0 (0.00%)
- **Channel Domain (`app`, `store`, `online` — case-insensitive, trimmed):**
  - Method: Helper column `=LOWER(TRIM($H2))` in Col J; `=COUNTIF($J$2:$J$156, "app")`, `=COUNTIF($J$2:$J$156, "store")`, `=COUNTIF($J$2:$J$156, "online")`, and `=COUNTBLANK($H$2:$H$156)`.
  - Defects & Counts: 0 invalid channel strings; 26 blank rows; 129 valid rows:
    - `app`: 23
    - `store`: 45
    - `online`: 61
- **Regional Aggregation (`purchase_amount` by `region`):**
  - Method: `=ROUND(SUMIF($B$2:$B$156, "<Region>", $G$2:$G$156), 2)`, `=COUNTIFS($B$2:$B$156, "<Region>", $G$2:$G$156, "<>")`, and `=COUNTBLANK($B$2:$B$156)`.
  - Totals & Counts:
    - North: Sum = 85,538.57 | Non-null count = 33
    - West: Sum = 64,542.50 | Non-null count = 27
    - South: Sum = 59,901.56 | Non-null count = 23
    - East: Sum = 72,111.44 | Non-null count = 24
    - Excluded (Blank Region): 32 rows
- **Out-of-Scope Anomalies (Sanity Sweep / Spec Limits):**
  - `age_group`, `product`, `satisfaction_score`, `nps_score`, `purchase_amount`, `response_date`: `validate_csv()` does not enforce domain or range validation on these fields; filter dropdowns show blanks across `age_group` (6), `satisfaction_score` (29), `nps_score` (11), and `purchase_amount` (21), with no other out-of-range values observed.