from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sentinelpay.data.local_pipeline import (  # noqa: E402
    PipelinePaths,
    build_audit_summary,
    connect,
    convert_csv_to_parquet,
    create_samples,
    create_share_bundle,
    join_transaction_identity,
    validate_raw_files,
    warn_about_disk_space,
    write_json,
    write_parquet_profile,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Prepare the local IEEE-CIS dataset without loading the full CSVs into RAM. "
            "The script converts CSV files to compressed Parquet, joins transaction and "
            "identity tables, profiles the data, and creates a compact share bundle."
        )
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Recreate outputs even when they already exist.",
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=4,
        help="DuckDB worker threads (default: 4).",
    )
    parser.add_argument(
        "--memory-limit",
        default="4GB",
        help='DuckDB memory limit, for example "2GB" or "8GB" (default: 4GB).',
    )
    parser.add_argument(
        "--representative-rows",
        type=int,
        default=2000,
        help="Rows in the representative train sample.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    paths = PipelinePaths.from_project_root(PROJECT_ROOT)
    paths.ensure_directories()
    raw = validate_raw_files(paths)
    warn_about_disk_space(paths, raw)

    database_path = paths.interim_dir / "sentinelpay.duckdb"
    connection = connect(database_path)
    connection.execute(f"SET threads = {max(args.threads, 1)}")
    connection.execute(f"SET memory_limit = '{args.memory_limit}'")
    connection.execute(f"SET temp_directory = '{paths.interim_dir.as_posix()}/duckdb_tmp'")

    prepared = {
        "train_transaction": paths.interim_dir / "train_transaction.parquet",
        "train_identity": paths.interim_dir / "train_identity.parquet",
        "test_transaction": paths.interim_dir / "test_transaction.parquet",
        "test_identity": paths.interim_dir / "test_identity.parquet",
        "train_joined": paths.interim_dir / "train_joined.parquet",
        "test_joined": paths.interim_dir / "test_joined.parquet",
    }

    convert_csv_to_parquet(
        connection,
        raw["train_transaction.csv"],
        prepared["train_transaction"],
        force=args.force,
    )
    convert_csv_to_parquet(
        connection,
        raw["train_identity.csv"],
        prepared["train_identity"],
        normalize_identity=True,
        force=args.force,
    )
    convert_csv_to_parquet(
        connection,
        raw["test_transaction.csv"],
        prepared["test_transaction"],
        force=args.force,
    )
    convert_csv_to_parquet(
        connection,
        raw["test_identity.csv"],
        prepared["test_identity"],
        normalize_identity=True,
        force=args.force,
    )

    join_transaction_identity(
        connection,
        prepared["train_transaction"],
        prepared["train_identity"],
        prepared["train_joined"],
        force=args.force,
    )
    join_transaction_identity(
        connection,
        prepared["test_transaction"],
        prepared["test_identity"],
        prepared["test_joined"],
        force=args.force,
    )

    for name, source in prepared.items():
        write_parquet_profile(connection, source, paths.audit_dir / f"{name}_profile.csv")

    summary = build_audit_summary(connection, raw, prepared)
    summary_path = paths.audit_dir / "local_data_summary.json"
    write_json(summary, summary_path)

    samples = create_samples(
        connection,
        prepared["train_joined"],
        prepared["test_joined"],
        paths.samples_dir,
        representative_rows=max(args.representative_rows, 1),
        force=args.force,
    )
    share_bundle = create_share_bundle(paths, samples)
    connection.close()

    print("\nSentinelPay local data preparation completed.")
    print(f"Prepared data: {paths.interim_dir}")
    print(f"Audit summary: {summary_path}")
    print(f"Compact share bundle: {share_bundle}")
    print("Do not commit data/raw, data/interim, data/samples, or the share bundle.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
