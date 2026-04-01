"""
risk_scorer.py - 商户续费风险评分引擎

风险评分 0~100：
- 登录活跃度 25%
- 功能使用深度 20%
- 支付健康 20%
- NPS满意度 20%
- 工单负担 15%
- 合同紧迫修正：距今<60天 → 分数×1.2（上限100）
"""

import pandas as pd
import numpy as np
from datetime import datetime


def _normalize(series: pd.Series, reverse: bool = False) -> pd.Series:
    """Min-Max归一化，reverse=True表示值越小越好（反向归一化）"""
    mn, mx = series.min(), series.max()
    if mx == mn:
        return pd.Series([0.5] * len(series), index=series.index)
    norm = (series - mn) / (mx - mn)
    return 1 - norm if reverse else norm


def compute_risk_scores(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """
    计算每个商户的风险评分。

    注意：风险分越高，表示商户越有流失风险（即越不健康）。
    各维度均转化为"风险贡献"，值越高越危险。
    """
    df = df.copy()

    weights = config.get("risk_scorer", {}).get("weights", {
        "login_activity": 0.25,
        "feature_depth": 0.20,
        "payment_health": 0.20,
        "nps_satisfaction": 0.20,
        "ticket_burden": 0.15,
    })
    urgency_days = config.get("risk_scorer", {}).get("contract_urgency_days", 60)
    urgency_mult = config.get("risk_scorer", {}).get("contract_urgency_multiplier", 1.2)
    high_thresh = config.get("risk_scorer", {}).get("risk_thresholds", {}).get("high", 70)
    med_thresh = config.get("risk_scorer", {}).get("risk_thresholds", {}).get("medium", 40)

    # 1. 登录活跃度风险：login少 + last_login_days_ago大 → 风险高
    login_norm = _normalize(df["login_count_30d"], reverse=True)       # 登录少→风险高
    last_login_norm = _normalize(df["last_login_days_ago"], reverse=False)  # 天数大→风险高
    activity_risk = (login_norm + last_login_norm) / 2

    # 2. 功能使用深度风险：feature少 → 风险高
    feature_risk = _normalize(df["feature_used_count"], reverse=True)

    # 3. 支付健康风险：逾期天数大 → 风险高
    payment_risk = _normalize(df["payment_overdue_days"], reverse=False)

    # 4. NPS满意度风险：NPS低 → 风险高（nps_score 0~10）
    nps_risk = 1 - (df["nps_score"] / 10)

    # 5. 工单负担风险：工单多 → 风险高
    ticket_risk = _normalize(df["support_tickets_30d"], reverse=False)

    # 加权合成原始风险分
    raw_score = (
        activity_risk * weights["login_activity"]
        + feature_risk * weights["feature_depth"]
        + payment_risk * weights["payment_health"]
        + nps_risk * weights["nps_satisfaction"]
        + ticket_risk * weights["ticket_burden"]
    ) * 100  # 映射到 0~100

    # 合同紧迫修正
    today = datetime.today()
    df["contract_end_date"] = pd.to_datetime(df["contract_end_date"])
    days_to_expiry = (df["contract_end_date"] - today).dt.days
    urgent_mask = days_to_expiry <= urgency_days
    raw_score = raw_score.where(~urgent_mask, (raw_score * urgency_mult).clip(upper=100))

    df["risk_score"] = raw_score.round(1)

    # 风险等级
    def _level(s):
        if s >= high_thresh:
            return "高"
        elif s >= med_thresh:
            return "中"
        else:
            return "低"

    df["risk_level"] = df["risk_score"].apply(_level)
    return df
