from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_SCORE_COLUMNS = {
    "TransactionID",
    "scored_at",
    "model_version",
    "fraud_probability",
    "risk_level",
    "recommended_action",
    "TransactionAmt",
}


def build_powerbi_tables(scores: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Build a compact star schema from scored transactions."""
    missing = REQUIRED_SCORE_COLUMNS.difference(scores.columns)
    if missing:
        raise ValueError(f"Missing columns for Power BI export: {sorted(missing)}")

    frame = scores.copy()
    frame["scored_at"] = pd.to_datetime(frame["scored_at"], utc=True, errors="raise")
    frame["DateKey"] = frame["scored_at"].dt.strftime("%Y%m%d").astype(int)
    frame["TimeKey"] = frame["scored_at"].dt.strftime("%H%M%S").astype(int)
    frame["amount_blocked"] = frame["TransactionAmt"].where(
        frame["recommended_action"].eq("decline"), 0.0
    )

    fact_columns = [
        "TransactionID",
        "DateKey",
        "TimeKey",
        "model_version",
        "fraud_probability",
        "risk_level",
        "recommended_action",
        "TransactionAmt",
        "amount_blocked",
    ]
    optional = ["isFraud", "latency_ms", "DeviceType", "ProductCD"]
    fact = frame[fact_columns + [column for column in optional if column in frame]].copy()

    dim_date = (
        frame[["DateKey", "scored_at"]]
        .assign(
            Date=lambda data: data["scored_at"].dt.date,
            Year=lambda data: data["scored_at"].dt.year,
            Month=lambda data: data["scored_at"].dt.month,
            MonthName=lambda data: data["scored_at"].dt.month_name(),
            Day=lambda data: data["scored_at"].dt.day,
            Weekday=lambda data: data["scored_at"].dt.day_name(),
        )
        .drop(columns="scored_at")
        .drop_duplicates("DateKey")
        .sort_values("DateKey")
    )

    dim_model = frame[["model_version"]].drop_duplicates().sort_values("model_version")
    dim_risk = frame[["risk_level"]].drop_duplicates().sort_values("risk_level")
    dim_action = (
        frame[["recommended_action"]].drop_duplicates().sort_values("recommended_action")
    )

    return {
        "FactFraudScore": fact,
        "DimDate": dim_date,
        "DimModel": dim_model,
        "DimRiskLevel": dim_risk,
        "DimAction": dim_action,
    }


def export_powerbi_csv(scores: pd.DataFrame, output_dir: str | Path) -> dict[str, Path]:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}
    for table_name, table in build_powerbi_tables(scores).items():
        path = destination / f"{table_name}.csv"
        table.to_csv(path, index=False)
        outputs[table_name] = path
    return outputs
