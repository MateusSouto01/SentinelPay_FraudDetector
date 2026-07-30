from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sentinelpay.data.audit import column_profile, compare_identity_files  # noqa: E402
from sentinelpay.data.io import read_identity  # noqa: E402


def main() -> int:
    raw = PROJECT_ROOT / "data" / "raw"
    output = PROJECT_ROOT / "reports" / "audits"
    output.mkdir(parents=True, exist_ok=True)

    train_path = raw / "train_identity.csv"
    test_path = raw / "test_identity.csv"
    if not train_path.exists() or not test_path.exists():
        print("train_identity.csv and test_identity.csv are required in data/raw")
        return 1

    train = read_identity(train_path)
    test = read_identity(test_path)
    column_profile(train).to_csv(output / "train_identity_profile.csv", index=False)
    column_profile(test).to_csv(output / "test_identity_profile.csv", index=False)

    comparison, summary = compare_identity_files(train_path, test_path)
    comparison.to_csv(output / "identity_train_test_comparison.csv", index=False)
    (output / "identity_audit_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    print(json.dumps(summary, indent=2))
    print(f"Audit outputs saved to: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
