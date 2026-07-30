from __future__ import annotations

from fastapi import FastAPI, HTTPException

from sentinelpay.api.schemas import ScoreResponse, TransactionRequest
from sentinelpay.models.policy import DecisionPolicy

app = FastAPI(
    title="SentinelPay API",
    version="0.1.0",
    description="Fraud-risk scoring API",
)
policy = DecisionPolicy()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "sentinelpay"}


@app.post("/score", response_model=ScoreResponse)
def score(request: TransactionRequest) -> ScoreResponse:
    # Temporary deterministic stub. Replaced by the registered model in the modeling phase.
    if "fraud_probability" not in request.features:
        raise HTTPException(
            status_code=503,
            detail="Model artifact not trained. Run the modeling pipeline first.",
        )

    probability = float(request.features["fraud_probability"])
    if not 0 <= probability <= 1:
        raise HTTPException(status_code=422, detail="fraud_probability must be between 0 and 1")

    risk_level, action = policy.decide(probability)
    return ScoreResponse(
        transaction_id=request.transaction_id,
        fraud_probability=probability,
        risk_level=risk_level,
        recommended_action=action,
        main_reasons=["model_stub_for_contract_validation"],
    )
