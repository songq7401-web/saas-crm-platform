"""
shap_explainer.py - SHAP风险归因解释器（基于权重贡献模拟）

用归一化权重计算各维度对risk_score的贡献值：
- shap_activity, shap_feature, shap_payment, shap_nps, shap_support
- shap_top_factor：贡献最大维度的中文名
"""

import pandas as pd
import numpy as np


def _normalize(series: pd.Series, reverse: bool = False) -> pd.Series:
    mn, mx = series.min(), series.max()
    if mx == mn:
        return pd.Series([0.5] * len(series), index=series.index)
    norm = (series - mn) / (mx - mn)
    return 1 - norm if reverse else norm


def compute_shap_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    模拟SHAP归因：将risk_score分解为各维度贡献值。
    正值表示该维度推高了风险，负值表示该维度降低了风险。
    以风险中值（50分）为基准，计算各维度偏差贡献。
    """
    df = df.copy()

    weights = {
        "activity": 0.25,
        "feature": 0.20,
        "payment": 0.20,
        "nps": 0.20,
        "support": 0.15,
    }

    # 各维度标准化后的风险贡献（0~1，越高越危险）
    activity_risk = (_normalize(df["login_count_30d"], reverse=True) +
                     _normalize(df["last_login_days_ago"], reverse=False)) / 2
    feature_risk = _normalize(df["feature_used_count"], reverse=True)
    payment_risk = _normalize(df["payment_overdue_days"], reverse=False)
    nps_risk = 1 - (df["nps_score"] / 10)
    support_risk = _normalize(df["support_tickets_30d"], reverse=False)

    # 以0.5为基准，转换为贡献偏差（-100~100范围内的贡献）
    df["shap_activity"] = ((activity_risk - 0.5) * weights["activity"] * 100).round(2)
    df["shap_feature"] = ((feature_risk - 0.5) * weights["feature"] * 100).round(2)
    df["shap_payment"] = ((payment_risk - 0.5) * weights["payment"] * 100).round(2)
    df["shap_nps"] = ((nps_risk - 0.5) * weights["nps"] * 100).round(2)
    df["shap_support"] = ((support_risk - 0.5) * weights["support"] * 100).round(2)

    # 找到贡献绝对值最大的维度
    factor_map = {
        "shap_activity": "登录活跃",
        "shap_feature": "功能使用",
        "shap_payment": "支付健康",
        "shap_nps": "客户满意",
        "shap_support": "工单压力",
    }

    shap_cols = list(factor_map.keys())

    def _top_factor(row):
        vals = {col: abs(row[col]) for col in shap_cols}
        top_col = max(vals, key=vals.get)
        return factor_map[top_col]

    df["shap_top_factor"] = df.apply(_top_factor, axis=1)
    return df
