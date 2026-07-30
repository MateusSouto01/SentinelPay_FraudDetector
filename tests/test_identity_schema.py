import pandas as pd

from sentinelpay.data.contracts import IDENTITY_CANONICAL_COLUMNS
from sentinelpay.data.io import normalize_identity_columns


def test_test_identity_columns_are_normalized() -> None:
    frame = pd.DataFrame(columns=["TransactionID", "id-01", "DeviceType"])
    normalized = normalize_identity_columns(frame)
    assert list(normalized.columns) == ["TransactionID", "id_01", "DeviceType"]


def test_identity_contract_contains_41_columns() -> None:
    assert len(IDENTITY_CANONICAL_COLUMNS) == 41
