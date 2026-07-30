from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

from sentinelpay.data.contracts import IDENTITY_CANONICAL_COLUMNS
from sentinelpay.data.io import read_identity


@dataclass
class IdentityValidationResult:
    file: str
    rows: int
    columns: int
    schema_valid: bool
    transaction_id_nulls: int
    transaction_id_duplicates: int
    exact_duplicate_rows: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def validate_identity_file(path: str | Path) -> IdentityValidationResult:
    frame = read_identity(path)
    return IdentityValidationResult(
        file=Path(path).name,
        rows=len(frame),
        columns=len(frame.columns),
        schema_valid=list(frame.columns) == IDENTITY_CANONICAL_COLUMNS,
        transaction_id_nulls=int(frame["TransactionID"].isna().sum()),
        transaction_id_duplicates=int(frame["TransactionID"].duplicated().sum()),
        exact_duplicate_rows=int(frame.duplicated().sum()),
    )
