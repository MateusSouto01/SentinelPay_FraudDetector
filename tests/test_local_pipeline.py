from sentinelpay.data.local_pipeline import (
    build_identity_projection,
    canonical_identity_column,
    quote_identifier,
)


def test_canonical_identity_column_normalizes_test_header() -> None:
    assert canonical_identity_column("id-01") == "id_01"
    assert canonical_identity_column("DeviceInfo") == "DeviceInfo"


def test_quote_identifier_escapes_double_quotes() -> None:
    assert quote_identifier('field"name') == '"field""name"'


def test_identity_projection_aliases_hyphenated_columns() -> None:
    projection = build_identity_projection(["TransactionID", "id-01", "DeviceType"])
    assert '"id-01" AS "id_01"' in projection
    assert '"TransactionID"' in projection
