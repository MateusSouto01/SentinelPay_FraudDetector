from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def main() -> int:
    source = (
        PROJECT_ROOT
        / "data"
        / "interim"
        / "train_joined.parquet"
    )

    output_dir = (
        PROJECT_ROOT
        / "powerbi"
        / "exports"
    )

    if not source.exists():
        print(f"Arquivo não encontrado: {source}")
        print("Execute antes: python scripts/prepare_local_data.py")
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Lendo: {source}")
    df = pd.read_parquet(source)

    print(f"Dimensão original: {df.shape}")

    # Features temporais relativas
    df["relative_day"] = (
        df["TransactionDT"] // 86_400
    ).astype("int32")

    df["relative_hour"] = (
        (df["TransactionDT"] // 3_600) % 24
    ).astype("int8")

    df["relative_week"] = (
        df["TransactionDT"] // 604_800
    ).astype("int16")

    # Faixas de valor
    df["amount_band"] = pd.cut(
        df["TransactionAmt"],
        bins=[
            float("-inf"),
            25,
            50,
            100,
            250,
            500,
            float("inf"),
        ],
        labels=[
            "Até 25",
            "25–50",
            "50–100",
            "100–250",
            "250–500",
            "Acima de 500",
        ],
    ).astype("string")

    # Presença de identidade
    if "DeviceType" in df.columns:
        df["has_identity"] = (
            df["DeviceType"].notna()
        ).astype("int8")
    else:
        df["has_identity"] = 0

    # Fato principal, enxuta para o Power BI
    fact_columns = [
        "TransactionID",
        "TransactionDT",
        "TransactionAmt",
        "isFraud",
        "ProductCD",
        "card4",
        "card6",
        "DeviceType",
        "DeviceInfo",
        "P_emaildomain",
        "R_emaildomain",
        "relative_day",
        "relative_hour",
        "relative_week",
        "amount_band",
        "has_identity",
    ]

    fact_columns = [
        column
        for column in fact_columns
        if column in df.columns
    ]

    fact_transactions = df[fact_columns].copy()

    fact_path = output_dir / "fact_transactions.csv"
    fact_transactions.to_csv(
        fact_path,
        index=False,
        encoding="utf-8-sig",
    )

    # Dimensão produto
    if "ProductCD" in df.columns:
        dim_product = (
            df[["ProductCD"]]
            .drop_duplicates()
            .sort_values("ProductCD")
        )

        dim_product.to_csv(
            output_dir / "dim_product.csv",
            index=False,
            encoding="utf-8-sig",
        )

    # Dimensão dispositivo
    device_columns = [
        column
        for column in ["DeviceType", "DeviceInfo"]
        if column in df.columns
    ]

    if device_columns:
        dim_device = (
            df[device_columns]
            .drop_duplicates()
            .reset_index(drop=True)
        )

        dim_device["device_id"] = (
            dim_device.index + 1
        )

        dim_device.to_csv(
            output_dir / "dim_device.csv",
            index=False,
            encoding="utf-8-sig",
        )

    # Dimensão tempo relativo
    dim_time = (
        df[
            [
                "relative_day",
                "relative_week",
                "relative_hour",
            ]
        ]
        .drop_duplicates()
        .sort_values(
            [
                "relative_day",
                "relative_hour",
            ]
        )
    )

    dim_time.to_csv(
        output_dir / "dim_time.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("\nArquivos exportados:")

    for path in sorted(output_dir.glob("*.csv")):
        size_mb = path.stat().st_size / 1024**2
        print(f"- {path.name}: {size_mb:.2f} MB")

    print(f"\nDestino: {output_dir}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())