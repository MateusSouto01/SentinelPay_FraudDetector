from __future__ import annotations

import numpy as np
import pandas as pd


def add_transaction_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Create leakage-safe row-level features available at transaction time."""
    result = frame.copy()

    if "TransactionAmt" in result:
        result["TransactionAmt_log1p"] = np.log1p(result["TransactionAmt"].clip(lower=0))
        result["TransactionAmt_cents"] = (
            (result["TransactionAmt"] - np.floor(result["TransactionAmt"])) * 100
        ).round()

    if "TransactionDT" in result:
        result["transaction_hour"] = (result["TransactionDT"] // 3600) % 24
        result["transaction_day"] = result["TransactionDT"] // 86400
        result["transaction_week"] = result["TransactionDT"] // (86400 * 7)

    return result
