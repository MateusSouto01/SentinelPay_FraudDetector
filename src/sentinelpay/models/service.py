from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib


class FraudModelService:
    def __init__(self, model_path: str | Path | None = None) -> None:
        self.model_path = Path(model_path) if model_path else None
        self.model: Any | None = None

    def load(self) -> None:
        if self.model_path is None or not self.model_path.exists():
            raise FileNotFoundError("A trained model artifact is not available yet")
        self.model = joblib.load(self.model_path)

    def predict_probability(self, features: dict[str, Any]) -> float:
        if self.model is None:
            raise RuntimeError("Model is not loaded")
        probability = self.model.predict_proba([features])[0, 1]
        return float(probability)
