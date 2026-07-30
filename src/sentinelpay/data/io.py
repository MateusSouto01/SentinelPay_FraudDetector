from __future__ import annotations

from pathlib import Path

import pandas as pd


def normalize_identity_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize IEEE-CIS test identity names from id-XX to id_XX."""
    rename_map = {
        column: column.replace("id-", "id_")
        for column in frame.columns
        if column.startswith("id-")
    }
    return frame.rename(columns=rename_map)


def read_identity(path: str | Path, **kwargs: object) -> pd.DataFrame:
    frame = pd.read_csv(path, low_memory=False, **kwargs)
    return normalize_identity_columns(frame)


def read_transaction(path: str | Path, **kwargs: object) -> pd.DataFrame:
    return pd.read_csv(path, low_memory=False, **kwargs)


def merge_transaction_identity(
    transactions: pd.DataFrame,
    identities: pd.DataFrame,
) -> pd.DataFrame:
    if not transactions["TransactionID"].is_unique:
        raise ValueError("TransactionID must be unique in the transaction table")
    if not identities["TransactionID"].is_unique:
        raise ValueError("TransactionID must be unique in the identity table")

    merged = transactions.merge(
        identities,
        on="TransactionID",
        how="left",
        validate="one_to_one",
    )
    if len(merged) != len(transactions):
        raise RuntimeError("Join changed transaction grain")
    return merged
