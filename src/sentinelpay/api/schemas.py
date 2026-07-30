from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class TransactionRequest(BaseModel):
    transaction_id: str
    features: dict[str, Any] = Field(default_factory=dict)


class ScoreResponse(BaseModel):
    transaction_id: str
    fraud_probability: float
    risk_level: str
    recommended_action: str
    main_reasons: list[str]
