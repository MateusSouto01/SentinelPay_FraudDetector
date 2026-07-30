import pandas as pd

from sentinelpay.bi.export import build_powerbi_tables


def test_powerbi_export_preserves_fact_grain() -> None:
    scores = pd.DataFrame(
        {
            "TransactionID": [1, 2],
            "scored_at": ["2026-07-20T12:00:00Z", "2026-07-20T13:00:00Z"],
            "model_version": ["v1", "v1"],
            "fraud_probability": [0.05, 0.90],
            "risk_level": ["low", "critical"],
            "recommended_action": ["approve", "decline"],
            "TransactionAmt": [100.0, 250.0],
        }
    )
    tables = build_powerbi_tables(scores)
    assert len(tables["FactFraudScore"]) == 2
    assert tables["FactFraudScore"]["TransactionID"].is_unique
    assert tables["FactFraudScore"]["amount_blocked"].sum() == 250.0
