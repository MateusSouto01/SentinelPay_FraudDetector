from __future__ import annotations

from pathlib import Path

import pandas as pd

from sentinelpay.data.io import read_identity


def column_profile(frame: pd.DataFrame) -> pd.DataFrame:
    rows = len(frame)
    profile = pd.DataFrame(
        {
            "column": frame.columns,
            "dtype": [str(dtype) for dtype in frame.dtypes],
            "null_count": frame.isna().sum().values,
            "null_rate": frame.isna().mean().values,
            "unique_count": [frame[column].nunique(dropna=True) for column in frame.columns],
        }
    )
    profile["rows"] = rows
    return profile.sort_values(["null_rate", "column"], ascending=[False, True])


def compare_identity_files(train_path: Path, test_path: Path) -> tuple[pd.DataFrame, dict]:
    train = read_identity(train_path)
    test = read_identity(test_path)

    comparison = pd.DataFrame(
        {
            "column": train.columns,
            "train_null_rate": train.isna().mean().values,
            "test_null_rate": test.isna().mean().values,
            "train_unique": [train[column].nunique(dropna=True) for column in train.columns],
            "test_unique": [test[column].nunique(dropna=True) for column in test.columns],
        }
    )
    comparison["null_rate_abs_diff"] = (
        comparison["train_null_rate"] - comparison["test_null_rate"]
    ).abs()

    summary = {
        "train_shape": list(train.shape),
        "test_shape": list(test.shape),
        "schemas_equal_after_normalization": list(train.columns) == list(test.columns),
        "train_transaction_id_unique": bool(train["TransactionID"].is_unique),
        "test_transaction_id_unique": bool(test["TransactionID"].is_unique),
        "transaction_id_overlap": int(
            len(set(train["TransactionID"]) & set(test["TransactionID"]))
        ),
        "train_exact_duplicate_rows": int(train.duplicated().sum()),
        "test_exact_duplicate_rows": int(test.duplicated().sum()),
    }
    return comparison.sort_values("null_rate_abs_diff", ascending=False), summary
