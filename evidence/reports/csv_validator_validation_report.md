# CSV Validator Validation Report

**File Path:** `evidence/reports/csv_validator_validation_report.md`  
**Date:** November 29, 2026  
**Automated Test Suite (`pytest`):** PASS (6 test functions / 12 test cases passing)  

---

## 1. Scope & Artefacts Evaluated

* **Application Under Test:** `src/csv_validator.py` (`run_config_validation()` and `validate_csv()`)
* **Configuration:** `config/rules.json`
* **Datasets Evaluated (Synthetic):**
  * **Dataset 1:** `data/survey_validation_dataset.csv` (`304` total records in Pandas; `303` non-blank `respondent_id` rows in Excel `COUNTA`)
  * **Dataset 2:** `data/survey_data_messy.csv` (`155` total records)
* **Independent Verification Source:** `evidence/defect_list_survey.md` (Excel `$`-anchored formulas and filter sweep)

---

## 2. Checks Executed

* **Layer 2 (`run_config_validation()` against `config/rules.json` on Dataset 1):**
  * **Schema Validation:** Exact header presence check across all 9 required fields (`respondent_id`, `gender`, `age`, `region`, `income_bracket`, `satisfaction_q1`, `satisfaction_q2`, `satisfaction_q3`, `total_score`).
  * **Age Bounds:** Inclusive range check (`18 <= age <= 100`).
  * **Region Domain:** Case-sensitive exact string match (`North`, `South`, `East`, `West`).
* **Layer 3 (`validate_csv()` on Dataset 2):**
  * **Primary Key Uniqueness:** Duplicate `respondent_id` detection (`primary_key_check`).
  * **Null Audit:** Missing value counts and percentages across all 9 columns (`null_audit`).
  * **Channel Domain:** Case-insensitive, whitespace-trimmed validation against allowed values `app`, `store`, `online` (`domain_check`).
  * **Regional Aggregation:** Sum (`2` decimal places) and non-null count of `purchase_amount` grouped by `region`, tracking blank-region exclusions (`aggregation_summary`).

---

## 3. Defects Found

| Defect ID | Dataset | Description | Severity | Second-Source Verification (`evidence/defect_list_survey.md`) |
| :--- | :--- | :--- | :--- | :--- |
| **DEF-001** | Dataset 1 | **Blank / Null Record Row (`NaN` ID):** 1 completely blank/null row exists in `survey_validation_dataset.csv` (`304` total rows vs. `303` non-blank IDs), appearing as `NaN` in `failed_records_list` and causing Pandas to upcast integer IDs to `float64` (`1023.0`, etc.). | High | Confirmed via discrepancy between Pandas `total_records: 304` (`failed_record_count: 9`) and Excel `=COUNTA($A$2:$A$304)` (`303` non-blank IDs / `8` failed rows). |
| **DEF-002** | Dataset 1 | **Age Out-of-Bounds / Null:** 6 non-blank rows (`5` unique IDs: `1023, 1089, 1211, 1212, 1213`, with `1089` appearing twice) plus 1 `NaN` row violate `18 <= age <= 100` (negative ages and nulls). | High | Verified via `=IF(OR($C2="", $C2<18, $C2>100), "FAIL", "PASS")` and filter dropdown (`6` non-blank failing rows + `1` blank row). |
| **DEF-003** | Dataset 1 | **Invalid Region Domain Values:** 2 non-blank rows (`1061, 1096`, e.g., `northh`) plus 1 `NaN` row fail the case-sensitive `North/South/East/West` check. | Medium | Verified via `=IF(ISNUMBER(MATCH(TRUE, EXACT($D2, {"North","South","East","West"}), 0)), "PASS", "FAIL")`. |
| **DEF-004** | Dataset 2 | **Duplicate Primary Keys (`respondent_id`):** 5 extra duplicate rows across 5 unique IDs (`R1015, R1017, R1076, R1099, R1132`). | High | Verified via `=COUNTIF($A$2:$A$156, $A2)>1` (`5` extra duplicate rows). |
| **DEF-005** | Dataset 2 | **High Null Rates Across Core Fields:** Missing values present in 6 of 9 columns, notably `region` (`32` / `20.65%`), `satisfaction_score` (`29` / `18.71%`), `channel` (`26` / `16.77%`), and `purchase_amount` (`21` / `13.55%`). | Medium | Verified via `=COUNTBLANK()` across `$A$2:$I$156` (exact column-by-column match with `null_audit`). |
| **DEF-006** | Dataset 2 | **Regional Aggregation Exclusion Loss:** 32 rows (`20.65%`) are excluded from regional `purchase_amount` rollups due to blank `region` values (`excluded_missing_region_rows: 32`). | Medium | Verified via `=COUNTBLANK($B$2:$B$156)` returning `32` excluded rows. |

---

## 4. Validation Results Summary

* **Dataset 1 (`data/survey_validation_dataset.csv`): FAIL (`"passed": false`)**
  * **Reason:** Fails Layer 2 `run_config_validation()` rules due to **9 failed records** out of **304 total records** (`6` non-blank age violations across 5 unique IDs, `2` non-blank region violations, and `1` blank `NaN` row).
* **Dataset 2 (`data/survey_data_messy.csv`): FAIL**
  * **Reason:** Fails Layer 3 `validate_csv()` data quality thresholds due to **5 extra duplicate `respondent_id` rows** (`R1015, R1017, R1076, R1099, R1132`) and high null rates (`26` null `channel` rows and `32` null `region` rows excluded from regional aggregation).

---

## 5. Limits & Out-of-Scope Findings

1. **Unvalidated Columns in Dataset 1 (`config/rules.json` Gaps):**
   * **`gender`:** Not enforced by `rules.json`; filter sweep revealed invalid values (`M`, `9`, `femle`).
   * **`satisfaction_q1` – `satisfaction_q3`:** No scale bounds enforced; `satisfaction_q1` contains values `> 5` and blanks, `satisfaction_q2` contains blanks, and `satisfaction_q3` contains negative scores.
   * **`total_score`:** No cross-column arithmetic check; contains values `> 15` and rows where `total_score <> SUM(satisfaction_q1:satisfaction_q3)`.
   * **`income_bracket`:** Not enforced by `rules.json` (no out-of-domain values observed in dropdown).
2. **Unvalidated Columns in Dataset 2 (`validate_csv()` Gaps):**
   * `age_group`, `product`, `satisfaction_score`, `nps_score`, `purchase_amount`, and `response_date` are not checked for domain values, numeric ranges, or date boundaries beyond null counting (`age_group`: 6 blanks, `satisfaction_score`: 29 blanks, `nps_score`: 11 blanks, `purchase_amount`: 21 blanks).
3. **Synthetic Data Constraint:**
   * Both CSV files are synthetic test datasets designed to exercise validation edge cases and do not represent production survey distributions.

---

## Appendix A: Raw Validator Output (Unedited)

### A.1 Dataset 1 (`=== Config-Driven Validation Result ===`)
```json
{
  "passed": false,
  "total_records": 304,
  "failed_record_count": 9,
  "failed_records_list": [
    1023.0,
    1061.0,
    1089.0,
    1096.0,
    1211.0,
    1212.0,
    1213.0,
    1089.0,
    NaN
  ],
  "Schema_information": {
    "Status": true,
    "missing_columns_list": []
  }
}
```

### A.2 Dataset 2 (`=== Messy Survey Validation Result ===`)
```json
{
  "primary_key_check": {
    "duplicate_ids": [
      "R1015",
      "R1017",
      "R1076",
      "R1099",
      "R1132"
    ],
    "extra_rows": 5
  },
  "null_audit": {
    "respondent_id": {
      "count": 0,
      "percent": 0.0
    },
    "region": {
      "count": 32,
      "percent": 20.65
    },
    "age_group": {
      "count": 6,
      "percent": 3.87
    },
    "product": {
      "count": 0,
      "percent": 0.0
    },
    "satisfaction_score": {
      "count": 29,
      "percent": 18.71
    },
    "nps_score": {
      "count": 11,
      "percent": 7.1
    },
    "purchase_amount": {
      "count": 21,
      "percent": 13.55
    },
    "channel": {
      "count": 26,
      "percent": 16.77
    },
    "response_date": {
      "count": 0,
      "percent": 0.0
    }
  },
  "domain_check": {
    "standardised_counts": {
      "app": 23,
      "store": 45,
      "online": 61
    },
    "invalid_values": [],
    "null_counts": 26
  },
  "aggregation_summary": {
    "by_region": {
      "East": {
        "sum": 72111.44,
        "count": 24
      },
      "North": {
        "sum": 85538.57,
        "count": 33
      },
      "South": {
        "sum": 59901.56,
        "count": 23
      },
      "West": {
        "sum": 64542.5,
        "count": 27
      }
    },
    "excluded_missing_region_rows": 32
  }
}
```

---

## Appendix B: Independent Check Summary (`evidence/defect_list_survey.md`)

| Check | Source Used | Expected (Excel Defect List) | Actual (`csv_validator.py`) | Match (Yes/No) | If No, Which Is Wrong & Why |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DS1: Schema Headers** | Excel header match (`$A$1:$I$1`) | 9/9 headers matched | `"Status": true`, `"missing_columns_list": []` | **Yes** | — |
| **DS1: Control Total Rows** | Excel `=COUNTA($A$2:$A$304)` | `303` | `304` | **No** | **Excel Expected (`303`) is undercounted.** `COUNTA` on `respondent_id` skipped a completely blank/null row (`NaN`) in the CSV; Pandas (`csv_validator.py`) accurately read all `304` data rows. |
| **DS1: Combined Rule Failures** | Excel helper flags (`$J$2:$K$304`) | `8` failed rows (`7` unique IDs) | `9` failed rows (`8` non-blank IDs + `NaN`) | **No** | **Excel Expected (`8`) is undercounted.** Excel's active filter range excluded the blank row skipped by `COUNTA`; Pandas caught that blank row (`NaN`) failing both `age` and `region` checks (`8 + 1 = 9`). |
| **DS2: Total Data Rows** | Excel row count (`$A$2:$A$156`) | `155` | `155` (`129` non-null channels + `26` nulls) | **Yes** | — |
| **DS2: PK Duplicate Rows** | Excel `=COUNTIF($A$2:$A$156, $A2)>1` | `5` extra rows (`R1015, R1017, R1076, R1099, R1132`) | `5` extra rows (`R1015, R1017, R1076, R1099, R1132`) | **Yes** | — |
| **DS2: Null Audit (All 9 Cols)** | Excel `=COUNTBLANK()` (`$A$2:$I$156`) | `0, 32, 6, 0, 29, 11, 21, 26, 0` | `0, 32, 6, 0, 29, 11, 21, 26, 0` | **Yes** | — |
| **DS2: Channel Domain** | Excel `=LOWER(TRIM($H2))` + `COUNTIF` | `app: 23`, `store: 45`, `online: 61`, `invalid: 0`, `blank: 26` | `app: 23`, `store: 45`, `online: 61`, `invalid_values: []`, `null_counts: 26` | **Yes** | — |
| **DS2: Regional Sums & Counts** | Excel `=ROUND(SUMIF(...),2)` & `COUNTIFS` | North: `85538.57` (`33`), West: `64542.5` (`27`), South: `59901.56` (`23`), East: `72111.44` (`24`), Blank: `32` | North: `85538.57` (`33`), West: `64542.5` (`27`), South: `59901.56` (`23`), East: `72111.44` (`24`), Excluded: `32` | **Yes** | — |
