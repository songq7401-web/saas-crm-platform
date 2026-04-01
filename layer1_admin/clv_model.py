"""
clv_model.py - 客户生命周期价值（CLV）模型

- churn_prob = sigmoid(0.08 × (risk_score - 50))
- CLV = monthly_revenue × 24 × (1 - churn_prob)
- clv_at_risk = CLV × churn_prob
- intervention_worth = CLV > 1000 AND risk_score > 70
"""

import pandas as pd
import numpy as np


def _sigmoid(x: float) -> float:
    return 1 / (1 + np.exp(-x))


def compute_clv(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """计算商户CLV及流失风险价值"""
    df = df.copy()

    k = config.get("clv_model", {}).get("sigmoid_k", 0.08)
    center = config.get("clv_model", {}).get("sigmoid_center", 50)
    months = config.get("clv_model", {}).get("forecast_months", 24)
    clv_thresh = config.get("clv_model", {}).get("intervention_clv_threshold", 1000)
    risk_thresh = config.get("clv_model", {}).get("intervention_risk_threshold", 70)

    df["churn_prob"] = df["risk_score"].apply(lambda s: _sigmoid(k * (s - center)))
    df["clv_estimated"] = (df["monthly_revenue"] * months * (1 - df["churn_prob"])).round(0)
    df["clv_at_risk"] = (df["clv_estimated"] * df["churn_prob"]).round(0)
    df["intervention_worth"] = (df["clv_estimated"] > clv_thresh) & (df["risk_score"] > risk_thresh)

    return df
