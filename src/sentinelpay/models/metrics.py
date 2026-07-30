from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from sklearn.metrics import average_precision_score, precision_recall_fscore_support, roc_auc_score


@dataclass
class ClassificationMetrics:
    threshold: float
    precision: float
    recall: float
    f1: float
    pr_auc: float
    roc_auc: float

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


def evaluate_binary(
    y_true: np.ndarray,
    y_score: np.ndarray,
    threshold: float,
) -> ClassificationMetrics:
    y_pred = (y_score >= threshold).astype(int)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true,
        y_pred,
        average="binary",
        zero_division=0,
    )
    return ClassificationMetrics(
        threshold=threshold,
        precision=float(precision),
        recall=float(recall),
        f1=float(f1),
        pr_auc=float(average_precision_score(y_true, y_score)),
        roc_auc=float(roc_auc_score(y_true, y_score)),
    )
