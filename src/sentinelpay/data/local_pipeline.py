from __future__ import annotations

import json
import shutil
import zipfile
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sentinelpay.data.contracts import RAW_REQUIRED_FILES


@dataclass(frozen=True)
class PreparedTableStats:
    name: str
    path: str
    rows: int
    columns: int
    unique_transaction_ids: int
    null_transaction_ids: int
    duplicate_transaction_ids: int
    size_bytes: int


@dataclass(frozen=True)
class PipelinePaths:
    project_root: Path
    raw_dir: Path
    interim_dir: Path
    samples_dir: Path
    audit_dir: Path

    @classmethod
    def from_project_root(cls, project_root: Path) -> PipelinePaths:
        root = project_root.resolve()
        return cls(
            project_root=root,
            raw_dir=root / "data" / "raw",
            interim_dir=root / "data" / "interim",
            samples_dir=root / "data" / "samples",
            audit_dir=root / "reports" / "audits",
        )

    def ensure_directories(self) -> None:
        for directory in (self.raw_dir, self.interim_dir, self.samples_dir, self.audit_dir):
            directory.mkdir(parents=True, exist_ok=True)


def canonical_identity_column(column: str) -> str:
    """Convert the IEEE-CIS test naming convention id-XX to id_XX."""
    return column.replace("id-", "id_") if column.startswith("id-") else column


def quote_identifier(identifier: str) -> str:
    """Quote a DuckDB identifier safely."""
    return '"' + identifier.replace('"', '""') + '"'


def sql_path(path: Path) -> str:
    """Return a single-quoted SQL string for a local path."""
    return "'" + path.resolve().as_posix().replace("'", "''") + "'"


def require_duckdb() -> Any:
    try:
        import duckdb  # type: ignore
    except ImportError as exc:  # pragma: no cover - exercised on user machines
        raise RuntimeError(
            'DuckDB is required. Run: pip install -e ".[dev,ml,api]"'
        ) from exc
    return duckdb


def connect(database_path: Path | None = None) -> Any:
    duckdb = require_duckdb()
    connection = duckdb.connect(str(database_path) if database_path else ":memory:")
    connection.execute("SET preserve_insertion_order = false")
    connection.execute("SET enable_progress_bar = true")
    return connection


def validate_raw_files(paths: PipelinePaths) -> dict[str, Path]:
    files = {name: paths.raw_dir / name for name in RAW_REQUIRED_FILES}
    missing = [name for name, path in files.items() if not path.exists()]
    if missing:
        formatted = "\n".join(f"  - {name}" for name in missing)
        raise FileNotFoundError(
            f"Missing IEEE-CIS files in {paths.raw_dir}:\n{formatted}"
        )
    return files


def describe_csv(connection: Any, source: Path) -> list[tuple[str, str]]:
    query = f"""
        DESCRIBE SELECT *
        FROM read_csv_auto(
            {sql_path(source)},
            header = true,
            sample_size = -1,
            ignore_errors = false
        )
    """
    return [(str(row[0]), str(row[1])) for row in connection.execute(query).fetchall()]


def build_identity_projection(columns: Iterable[str]) -> str:
    expressions: list[str] = []
    for source_name in columns:
        target_name = canonical_identity_column(source_name)
        source_sql = quote_identifier(source_name)
        if source_name == target_name:
            expressions.append(source_sql)
        else:
            expressions.append(f"{source_sql} AS {quote_identifier(target_name)}")
    return ",\n                ".join(expressions)


def convert_csv_to_parquet(
    connection: Any,
    source: Path,
    target: Path,
    *,
    normalize_identity: bool = False,
    force: bool = False,
) -> None:
    if target.exists() and not force:
        print(f"[skip] {target.name} already exists")
        return

    target.parent.mkdir(parents=True, exist_ok=True)
    projection = "*"
    if normalize_identity:
        columns = [name for name, _ in describe_csv(connection, source)]
        canonical = [canonical_identity_column(name) for name in columns]
        if len(canonical) != len(set(canonical)):
            raise ValueError(f"Column normalization creates duplicates in {source.name}")
        projection = build_identity_projection(columns)

    query = f"""
        COPY (
            SELECT
                {projection}
            FROM read_csv_auto(
                {sql_path(source)},
                header = true,
                sample_size = -1,
                ignore_errors = false
            )
        ) TO {sql_path(target)} (
            FORMAT PARQUET,
            COMPRESSION ZSTD,
            ROW_GROUP_SIZE 100000
        )
    """
    print(f"[convert] {source.name} -> {target.name}")
    connection.execute(query)


def parquet_columns(connection: Any, source: Path) -> list[str]:
    query = f"DESCRIBE SELECT * FROM read_parquet({sql_path(source)})"
    return [str(row[0]) for row in connection.execute(query).fetchall()]


def join_transaction_identity(
    connection: Any,
    transaction_path: Path,
    identity_path: Path,
    target: Path,
    *,
    force: bool = False,
) -> None:
    if target.exists() and not force:
        print(f"[skip] {target.name} already exists")
        return

    identity_columns = [
        name for name in parquet_columns(connection, identity_path) if name != "TransactionID"
    ]
    identity_projection = ",\n                ".join(
        f"i.{quote_identifier(name)} AS {quote_identifier(name)}" for name in identity_columns
    )
    if identity_projection:
        identity_projection = ",\n                " + identity_projection

    query = f"""
        COPY (
            SELECT
                t.*,
                (i.TransactionID IS NOT NULL) AS has_identity
                {identity_projection}
            FROM read_parquet({sql_path(transaction_path)}) AS t
            LEFT JOIN read_parquet({sql_path(identity_path)}) AS i
                USING (TransactionID)
        ) TO {sql_path(target)} (
            FORMAT PARQUET,
            COMPRESSION ZSTD,
            ROW_GROUP_SIZE 100000
        )
    """
    print(f"[join] {transaction_path.name} + {identity_path.name} -> {target.name}")
    connection.execute(query)


def table_stats(connection: Any, name: str, source: Path) -> PreparedTableStats:
    rows, unique_ids, null_ids = connection.execute(
        f"""
        SELECT
            COUNT(*)::BIGINT,
            COUNT(DISTINCT TransactionID)::BIGINT,
            COUNT(*) FILTER (WHERE TransactionID IS NULL)::BIGINT
        FROM read_parquet({sql_path(source)})
        """
    ).fetchone()
    column_count = len(parquet_columns(connection, source))
    duplicate_ids = max(int(rows) - int(null_ids) - int(unique_ids), 0)
    return PreparedTableStats(
        name=name,
        path=str(source.relative_to(source.parents[2])),
        rows=int(rows),
        columns=column_count,
        unique_transaction_ids=int(unique_ids),
        null_transaction_ids=int(null_ids),
        duplicate_transaction_ids=duplicate_ids,
        size_bytes=source.stat().st_size,
    )


def write_parquet_profile(connection: Any, source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    query = f"SUMMARIZE SELECT * FROM read_parquet({sql_path(source)})"
    print(f"[profile] {source.name} -> {target.name}")
    profile = connection.execute(query).fetchdf()
    profile.to_csv(target, index=False)


def _copy_query_to_parquet(connection: Any, query: str, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    connection.execute(
        f"""
        COPY ({query}) TO {sql_path(target)} (
            FORMAT PARQUET,
            COMPRESSION ZSTD
        )
        """
    )


def create_samples(
    connection: Any,
    train_joined: Path,
    test_joined: Path,
    samples_dir: Path,
    *,
    representative_rows: int = 2000,
    enriched_fraud_rows: int = 500,
    enriched_legit_rows: int = 1000,
    test_rows: int = 1000,
    force: bool = False,
) -> list[Path]:
    samples_dir.mkdir(parents=True, exist_ok=True)
    outputs = [
        samples_dir / "train_representative_sample.parquet",
        samples_dir / "train_fraud_enriched_sample.parquet",
        samples_dir / "test_sample.parquet",
    ]
    if all(path.exists() for path in outputs) and not force:
        print("[skip] sample files already exist")
        return outputs

    representative_query = f"""
        SELECT *
        FROM read_parquet({sql_path(train_joined)})
        ORDER BY hash(TransactionID)
        LIMIT {int(representative_rows)}
    """
    _copy_query_to_parquet(connection, representative_query, outputs[0])

    enriched_query = f"""
        WITH ranked AS (
            SELECT
                *,
                ROW_NUMBER() OVER (
                    PARTITION BY isFraud
                    ORDER BY hash(TransactionID)
                ) AS __sample_rank
            FROM read_parquet({sql_path(train_joined)})
        )
        SELECT * EXCLUDE (__sample_rank)
        FROM ranked
        WHERE
            (isFraud = 1 AND __sample_rank <= {int(enriched_fraud_rows)})
            OR
            (isFraud = 0 AND __sample_rank <= {int(enriched_legit_rows)})
    """
    _copy_query_to_parquet(connection, enriched_query, outputs[1])

    test_query = f"""
        SELECT *
        FROM read_parquet({sql_path(test_joined)})
        ORDER BY hash(TransactionID)
        LIMIT {int(test_rows)}
    """
    _copy_query_to_parquet(connection, test_query, outputs[2])
    print(f"[samples] created {len(outputs)} compact sample files")
    return outputs


def build_audit_summary(
    connection: Any,
    raw_files: dict[str, Path],
    prepared_files: dict[str, Path],
) -> dict[str, Any]:
    stats = {
        name: asdict(table_stats(connection, name, path))
        for name, path in prepared_files.items()
    }

    train_transaction = prepared_files["train_transaction"]
    train_joined = prepared_files["train_joined"]
    fraud_rows, legitimate_rows, fraud_rate = connection.execute(
        f"""
        SELECT
            COUNT(*) FILTER (WHERE isFraud = 1)::BIGINT,
            COUNT(*) FILTER (WHERE isFraud = 0)::BIGINT,
            AVG(isFraud::DOUBLE)
        FROM read_parquet({sql_path(train_transaction)})
        """
    ).fetchone()
    min_dt, max_dt, min_amount, max_amount = connection.execute(
        f"""
        SELECT
            MIN(TransactionDT),
            MAX(TransactionDT),
            MIN(TransactionAmt),
            MAX(TransactionAmt)
        FROM read_parquet({sql_path(train_transaction)})
        """
    ).fetchone()
    identity_rows, without_identity_rows = connection.execute(
        f"""
        SELECT
            COUNT(*) FILTER (WHERE has_identity)::BIGINT,
            COUNT(*) FILTER (WHERE NOT has_identity)::BIGINT
        FROM read_parquet({sql_path(train_joined)})
        """
    ).fetchone()

    return {
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "raw_files": {
            name: {"path": str(path), "size_bytes": path.stat().st_size}
            for name, path in raw_files.items()
        },
        "prepared_tables": stats,
        "train_target": {
            "fraud_rows": int(fraud_rows),
            "legitimate_rows": int(legitimate_rows),
            "fraud_rate": float(fraud_rate),
        },
        "train_ranges": {
            "transaction_dt_min": int(min_dt),
            "transaction_dt_max": int(max_dt),
            "transaction_amount_min": float(min_amount),
            "transaction_amount_max": float(max_amount),
        },
        "train_identity_coverage": {
            "with_identity_rows": int(identity_rows),
            "without_identity_rows": int(without_identity_rows),
            "coverage_rate": float(identity_rows / (identity_rows + without_identity_rows)),
        },
    }


def write_json(payload: dict[str, Any], target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def create_share_bundle(
    paths: PipelinePaths,
    sample_paths: Iterable[Path],
    target: Path | None = None,
) -> Path:
    output = target or paths.audit_dir / "sentinelpay_data_snapshot.zip"
    candidates = [
        *sorted(paths.audit_dir.glob("local_*.json")),
        *sorted(paths.audit_dir.glob("*_profile.csv")),
        *sample_paths,
    ]
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for source in candidates:
            if source.exists() and source != output:
                archive.write(source, source.relative_to(paths.project_root))
    return output


def warn_about_disk_space(paths: PipelinePaths, raw_files: dict[str, Path]) -> None:
    raw_bytes = sum(path.stat().st_size for path in raw_files.values())
    free_bytes = shutil.disk_usage(paths.project_root).free
    recommended = raw_bytes * 2
    if free_bytes < recommended:
        print(
            "[warning] Free disk space is below twice the raw dataset size. "
            "Parquet conversion may run out of space."
        )
