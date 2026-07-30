from __future__ import annotations

import json
import sys
from pathlib import Path



PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from sentinelpay.data.contracts import RAW_REQUIRED_FILES  # noqa: E402
from sentinelpay.data.validation import validate_identity_file  # noqa: E402


def main() -> int:
    raw_dir = PROJECT_ROOT / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    print("SentinelPay data bootstrap")
    print(f"Raw directory: {raw_dir}")

    missing = [name for name in RAW_REQUIRED_FILES if not (raw_dir / name).exists()]
    if missing:
        print("\nMissing required files:")
        for name in missing:
            print(f"  - {name}")
        if (raw_dir / "SentinelPay.rar").exists():
            print(
                "\nSentinelPay.rar was found. Extract train_transaction.csv and "
                "test_transaction.csv into data/raw using WinRAR or 7-Zip."
            )
    else:
        print("\nAll four IEEE-CIS files are present.")

    results = []
    for name in ("train_identity.csv", "test_identity.csv"):
        path = raw_dir / name
        if path.exists():
            results.append(validate_identity_file(path).to_dict())

    if results:
        output = PROJECT_ROOT / "reports" / "audits" / "bootstrap_validation.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"Identity validation saved to: {output}")

    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
