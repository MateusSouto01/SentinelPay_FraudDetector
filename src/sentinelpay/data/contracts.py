from __future__ import annotations

IDENTITY_CANONICAL_COLUMNS = [
    "TransactionID",
    *[f"id_{index:02d}" for index in range(1, 39)],
    "DeviceType",
    "DeviceInfo",
]

RAW_REQUIRED_FILES = (
    "train_transaction.csv",
    "train_identity.csv",
    "test_transaction.csv",
    "test_identity.csv",
)

TRANSACTION_REQUIRED_COLUMNS = {
    "TransactionID",
    "TransactionDT",
    "TransactionAmt",
    "ProductCD",
}
