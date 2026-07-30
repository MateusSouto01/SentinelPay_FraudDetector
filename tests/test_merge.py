import pandas as pd

from sentinelpay.data.io import merge_transaction_identity


def test_left_join_preserves_transaction_grain() -> None:
    transactions = pd.DataFrame({"TransactionID": [1, 2], "TransactionAmt": [10.0, 20.0]})
    identities = pd.DataFrame({"TransactionID": [2], "DeviceType": ["mobile"]})
    merged = merge_transaction_identity(transactions, identities)
    assert len(merged) == 2
    assert merged.loc[merged["TransactionID"] == 1, "DeviceType"].isna().all()
