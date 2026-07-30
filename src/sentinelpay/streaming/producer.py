from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd


def iter_transaction_events(path: str | Path, delay_seconds: float = 0.0):
    """Yield historical rows as ordered JSON-like events for a future Kafka producer."""
    frame = pd.read_csv(path, low_memory=False).sort_values("TransactionDT")
    for record in frame.to_dict(orient="records"):
        yield json.dumps(record, default=str)
        if delay_seconds:
            time.sleep(delay_seconds)
