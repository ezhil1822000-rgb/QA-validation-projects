"""Source-to-target dataset reconciliation utilities.

Known limits:
- No automated per-group diff/status check (aggregates are reported side by side).
- No in-script mock DataFrames (uses CSV inputs from data/).
- Duplicate join keys are not deduplicated prior to merge.
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd


DEFAULT_SOURCE_PATH = Path("data/source_orders.csv")
DEFAULT_TARGET_PATH = Path("data/target_orders.csv")


def load_csv(path: Path | str) -> pd.DataFrame:
    """Load a CSV file into a pandas DataFrame."""
    return pd.read_csv(Path(path))


def reconcile_datasets(
    source_df: pd.DataFrame,
    target_df: pd.DataFrame,
    key: str,
) -> dict:
    """Reconcile source and target DataFrames on a join key.

    Identifies matched, dropped (source-only), and orphan (target-only) records,
    and summarizes matched purchase_amount sums and counts by region and channel.
    """
    total_source = len(source_df)
    total_target = len(target_df)

    merge_df = pd.merge(
        source_df,
        target_df,
        on=key,
        how="outer",
        indicator=True,
        suffixes=("_src", "_tgt"),
    )

    both_df = merge_df[merge_df["_merge"] == "both"]
    matched_count = len(both_df)

    left_s_df = merge_df[merge_df["_merge"] == "left_only"]
    dropped_count = len(left_s_df)

    right_t_df = merge_df[merge_df["_merge"] == "right_only"]
    orphan_count = len(right_t_df)

    status = "FAIL" if (dropped_count >= 1 or orphan_count >= 1) else "PASS"

    grp_src = both_df.groupby(["region_src", "channel_src"]).agg(
        {"purchase_amount_src": ["sum", "count"]}
    )
    grp_tgt = both_df.groupby(["region_tgt", "channel_tgt"]).agg(
        {"purchase_amount_tgt": ["sum", "count"]}
    )

    grp_src.index = ["_".join(map(str, row)) for row in grp_src.index]
    grp_src.columns = ["_".join(column) for column in grp_src.columns]
    grp_tgt.index = ["_".join(map(str, row)) for row in grp_tgt.index]
    grp_tgt.columns = ["_".join(column) for column in grp_tgt.columns]

    return {
        "reconciliation_status": status,
        "record_counts": {
            "total_source": int(total_source),
            "total_target": int(total_target),
            "matched_count": int(matched_count),
            "dropped_count": int(dropped_count),
            "orphan_count": int(orphan_count),
        },
        "discrepancies": {
            "dropped_ids": left_s_df[key].tolist(),
            "orphan_ids": right_t_df[key].tolist(),
        },
        "matched_ids": both_df[key].tolist(),
        "aggregation_summary": {
            "source": grp_src.to_dict(orient="index"),
            "target": grp_tgt.to_dict(orient="index"),
        },
    }


def main() -> None:
    """Run reconciliation against default synthetic source/target datasets."""
    source_df = load_csv(DEFAULT_SOURCE_PATH)
    target_df = load_csv(DEFAULT_TARGET_PATH)
    rec = reconcile_datasets(source_df, target_df, "respondent_id")
    print(json.dumps(rec, indent=2))


if __name__ == "__main__":
    main()
