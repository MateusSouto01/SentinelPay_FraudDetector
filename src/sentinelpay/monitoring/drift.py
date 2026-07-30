from __future__ import annotations

import pandas as pd


def missingness_drift(reference: pd.DataFrame, current: pd.DataFrame) -> pd.DataFrame:
    shared = reference.columns.intersection(current.columns)
    result = pd.DataFrame(
        {
            "column": shared,
            "reference_null_rate": reference[shared].isna().mean().values,
            "current_null_rate": current[shared].isna().mean().values,
        }
    )
    result["absolute_change"] = (
        result["current_null_rate"] - result["reference_null_rate"]
    ).abs()
    return result.sort_values("absolute_change", ascending=False)
