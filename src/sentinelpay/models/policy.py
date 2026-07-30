from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DecisionPolicy:
    step_up_threshold: float = 0.15
    review_threshold: float = 0.40
    decline_threshold: float = 0.70

    def decide(self, probability: float) -> tuple[str, str]:
        if probability >= self.decline_threshold:
            return "critical", "decline"
        if probability >= self.review_threshold:
            return "high", "manual_review"
        if probability >= self.step_up_threshold:
            return "medium", "step_up_authentication"
        return "low", "approve"
