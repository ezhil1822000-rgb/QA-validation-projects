"""CSV validation utilities for survey datasets.

Combines:
- Safe raw CSV file inspection (missing file, bad encoding, empty file, malformed rows)
- Config-driven schema and rule validation (driven by config/rules.json)
- Messy survey checks (primary key duplicates, null audit, channel domain check, regional aggregation)
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
import pandas as pd


REQUIRED_COLUMNS = {
    "respondent_id",
    "gender",
    "age",
    "region",
    "income_bracket",
    "satisfaction_q1",
    "satisfaction_q2",
    "satisfaction_q3",
    "total_score",
}

ALLOWED_CHANNELS = ["app", "store", "online"]


# ---------------------------------------------------------------------------
# Layer 1: Safe Raw CSV Inspection & Loaders 
# ---------------------------------------------------------------------------

def load_raw_csv(file_path: Path | str) -> dict:
    """Safely inspect a raw CSV file for file, encoding, empty, or malformed-row errors."""
    try:
        with open(file_path, mode="r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            header_count = len(header)
            rows = []
            for row in reader:
                if len(row) != header_count:
                    return {
                        "status": "FAILED",
                        "header": [],
                        "rows": [],
                        "row_count": 0,
                        "error": "MALFORMED_ROWS",
                    }
                rows.append(row)
            return {
                "status": "SUCCESS",
                "header": list(header),
                "rows": rows,
                "row_count": len(rows),
                "error": None,
            }
    except StopIteration:
        return {
            "status": "FAILED",
            "header": [],
            "rows": [],
            "row_count": 0,
            "error": "EMPTY_FILE",
        }
    except FileNotFoundError:
        return {
            "status": "FAILED",
            "header": [],
            "rows": [],
            "row_count": 0,
            "error": "FILE_NOT_FOUND",
        }
    except UnicodeDecodeError:
        return {
            "status": "FAILED",
            "header": [],
            "rows": [],
            "row_count": 0,
            "error": "DECODE_ERROR",
        }


def rules_loader(rules_file: Path | str) -> dict:
    """Load JSON validation rules from disk."""
    rules_path = Path(rules_file)
    with open(rules_path, mode="r", encoding="utf-8") as rules_stream:
        return json.load(rules_stream)


def load_csv(csv_path: Path | str) -> pd.DataFrame:
    """Read a CSV file into a pandas DataFrame."""
    return pd.read_csv(Path(csv_path))


# ---------------------------------------------------------------------------
# Layer 2: Config-Driven Schema & Rule Validation 
# ---------------------------------------------------------------------------

def schema_validator(output: pd.DataFrame, schema_columns: set | list) -> dict:
    """Validate that all required schema columns are present in the DataFrame."""
    missing = set(schema_columns) - set(output.columns)
    return {
        "Status": False if missing else True,
        "missing_columns_list": sorted(list(missing)),
    }


def rules_validator(
    rules: dict,
    csv_file: pd.DataFrame,
    schema_validator_payload: dict,
) -> dict:
    """Validate age bounds and allowed regions using rules loaded from JSON config."""
    csv_copy = csv_file.copy()
    total_records = len(csv_copy)

    valid_mask = (
        (csv_copy["age"] >= rules["age"]["minimum"])
        & (csv_copy["age"] <= rules["age"]["maximum"])
        & (csv_copy["region"].isin(rules["region"]))
    )
    failed_csv = csv_copy[~valid_mask]
    failed_records = len(failed_csv)

    return {
        "passed": True if (not failed_records) else False,
        "total_records": int(total_records),
        "failed_record_count": int(failed_records),
        "failed_records_list": failed_csv["respondent_id"].tolist(),
        "Schema_information": schema_validator_payload,
    }


def passive_rules_validator(schema_validator_payload: dict) -> dict:
    """Return a structured failure payload when schema validation fails."""
    return {
        "passed": False,
        "total_records": None,
        "failed_record_count": None,
        "failed_records_list": [],
        "Schema_information": schema_validator_payload,
    }


def json_dumper(
    result_payload: dict,
    json_folder: Path | str,
    filename: str = "payload.json",
) -> Path:
    """Write a validation payload dictionary to a JSON file."""
    writing_folder = Path(json_folder)
    writing_folder.mkdir(parents=True, exist_ok=True)
    file_path = writing_folder / filename
    with open(file_path, mode="w", encoding="utf-8") as writer:
        json.dump(result_payload, writer, indent=2)
    return file_path


def run_config_validation(
    rules_path: Path | str = Path("config/rules.json"),
    csv_path: Path | str = Path("data/survey_validation_dataset.csv"),
    output_folder: Path | str | None = Path("evidence/reports"),
) -> dict:
    """Run the end-to-end config-driven schema and rule validation pipeline."""
    rules = rules_loader(rules_path)
    csv_data = load_csv(csv_path)
    required_cols = rules.get("required_columns", REQUIRED_COLUMNS)
    schema_payload = schema_validator(csv_data, required_cols)

    if schema_payload["Status"]:
        result_payload = rules_validator(rules, csv_data, schema_payload)
    else:
        result_payload = passive_rules_validator(schema_payload)

    if output_folder is not None:
        json_dumper(result_payload, output_folder)

    return result_payload


# ---------------------------------------------------------------------------
# Layer 3: Messy Survey Dataset Checks 
# ---------------------------------------------------------------------------

def primary_key_check(df: pd.DataFrame) -> dict:
    """Detect duplicate respondent_id values and count extra duplicate rows."""
    sorted_df = df.sort_values(by="respondent_id")
    dup = sorted_df["respondent_id"][
        sorted_df.duplicated(subset="respondent_id", keep=False)
    ]
    pk_unique_dup = dup.unique()
    pk_unique_dup_list = pk_unique_dup.tolist()
    extra_rows = int(len(dup) - len(pk_unique_dup))
    return {
        "duplicate_ids": pk_unique_dup_list,
        "extra_rows": extra_rows,
    }


def null_audit(df: pd.DataFrame) -> dict:
    """Return null count and percentage for every column in the DataFrame."""
    counts = df.isna().sum()
    percents = (counts / len(df) * 100) if len(df) > 0 else counts * 0.0

    result = {}
    for column in counts.index:
        result[column] = {
            "count": int(counts[column]),
            "percent": round(float(percents[column]), 2),
        }
    return result


def domain_check(
    df: pd.DataFrame,
    null_counts: int,
    allowed: list[str] | None = None,
) -> dict:
    """Standardize channel values, count allowed channels, and flag invalid values."""
    allowed_values = allowed if allowed is not None else ALLOWED_CHANNELS
    copy_df = df.copy()
    copy_df["channel"] = copy_df["channel"].str.lower().str.strip()

    allowed_df = copy_df[copy_df["channel"].isin(allowed_values)]
    grp = allowed_df.groupby("channel")["channel"].agg("count")

    standardised_counts = {}
    for channel in allowed_values:
        if channel in grp.index:
            standardised_counts[channel] = int(grp[channel])
        else:
            standardised_counts[channel] = 0

    unallowed_df = copy_df[
        ~((copy_df["channel"].isin(allowed_values)) | (copy_df["channel"].isna()))
    ]
    invalid_values = unallowed_df["channel"].unique().tolist()

    return {
        "standardised_counts": standardised_counts,
        "invalid_values": invalid_values,
        "null_counts": int(null_counts),
    }


def aggregation_summary(df: pd.DataFrame, missing: int) -> dict:
    """Compute purchase_amount sum and non-null count grouped by region."""
    reg_sum = df.groupby("region")["purchase_amount"].agg("sum")
    reg_count = df.groupby("region")["purchase_amount"].agg("count")

    by_region = {}
    for region_name in reg_sum.index:
        by_region[region_name] = {
            "sum": round(float(reg_sum[region_name]), 2),
            "count": int(reg_count[region_name]),
        }

    return {
        "by_region": by_region,
        "excluded_missing_region_rows": int(missing),
    }


def validate_csv(
    filepath: Path | str = Path("data/survey_data_messy.csv"),
) -> dict:
    """Run primary key, null, channel domain, and regional aggregation checks."""
    df = load_csv(filepath)
    pk_check = primary_key_check(df)
    null_result = null_audit(df)
    dc = domain_check(df, null_result["channel"]["count"])
    ags = aggregation_summary(df, null_result["region"]["count"])

    return {
        "primary_key_check": pk_check,
        "null_audit": null_result,
        "domain_check": dc,
        "aggregation_summary": ags,
    }


def main() -> None:
    """Run local validation scripts when executed directly."""
    config_path = Path("config/rules.json")
    validation_csv = Path("data/survey_validation_dataset.csv")
    messy_csv = Path("data/survey_data_messy.csv")

    if config_path.exists() and validation_csv.exists():
        print("=== Config-Driven Validation Result ===")
        print(json.dumps(run_config_validation(config_path, validation_csv), indent=2))

    if messy_csv.exists():
        print("\n=== Messy Survey Validation Result ===")
        print(json.dumps(validate_csv(messy_csv), indent=2))


if __name__ == "__main__":
    main()
