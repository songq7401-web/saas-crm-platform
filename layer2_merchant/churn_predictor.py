"""
churn_predictor.py - 消费者流失风险预测器

流失风险评分(0~100)：
- 最近活跃 35%：last_purchase_days_ago越大风险越高
- 消费频次 25%：purchase_count_90d越小风险越高
- 消费金额 20%：total_spend_90d越小风险越高
- 投诉退款 15%：complaint + refund越多风险越高
- 优惠依赖 5%：coupon_rate越高风险越高（高依赖→自然购买意愿低）

输出：consumer_churn_score, consumer_churn_level(高/中/低)
"""

import pandas as pd
import numpy as np


def _normalize(series: pd.Series, reverse: bool = False) -> pd.Series:
    mn, mx = series.min(), series.max()
    if mx == mn:
        return pd.Series([0.5] * len(series), index=series.index)
    norm = (series - mn) / (mx - mn)
    return 1 - norm if reverse else norm


def predict_churn_risk(df: pd.DataFrame) -> pd.DataFrame:
    """计算每个消费者的流失风险评分"""
    df = df.copy()

    # 1. 最近活跃风险：天数大→风险高
    recency_risk = _normalize(df["last_purchase_days_ago"], reverse=False)

    # 2. 消费频次风险：次数少→风险高
    frequency_risk = _normalize(df["purchase_count_90d"], reverse=True)

    # 3. 消费金额风险：金额小→风险高
    monetary_risk = _normalize(df["total_spend_90d"], reverse=True)

    # 4. 投诉退款风险：complaint + refund 综合
    complaint_refund = df["complaint_count_90d"] + df["refund_count_90d"]
    cr_risk = _normalize(complaint_refund, reverse=False)

    # 5. 优惠依赖风险：coupon_rate高→风险高
    coupon_risk = df["coupon_rate"].clip(0, 1)  # 已经是0~1范围

    # 加权合成
    churn_score = (
        recency_risk * 0.35
        + frequency_risk * 0.25
        + monetary_risk * 0.20
        + cr_risk * 0.15
        + coupon_risk * 0.05
    ) * 100

    df["consumer_churn_score"] = churn_score.round(1)

    def _level(s):
        if s >= 70:
            return "高"
        elif s >= 40:
            return "中"
        else:
            return "低"

    df["consumer_churn_level"] = df["consumer_churn_score"].apply(_level)
    return df
