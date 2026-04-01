"""
rfm_engine.py - RFM分层引擎

R分(1~5): ≤7天=5, ≤30=4, ≤60=3, ≤90=2, >90=1
F分(1~5): ≥10=5, ≥6=4, ≥3=3, ≥1=2, =0=1
M分(1~5): ≥2000=5, ≥800=4, ≥300=3, ≥100=2, <100=1
rfm_score = R×0.35 + F×0.35 + M×0.30

rfm_segment:
  高价值VIP: R≥4, F≥4, M≥4
  潜力用户: rfm_score≥3.5
  一般活跃: rfm_score≥2.5
  沉默用户: rfm_score≥1.5
  流失预警: rfm_score≥1.0
  已流失: rfm_score<1.0（或R=1）
"""

import pandas as pd


def _r_score(days: float) -> int:
    if days <= 7:
        return 5
    elif days <= 30:
        return 4
    elif days <= 60:
        return 3
    elif days <= 90:
        return 2
    else:
        return 1


def _f_score(count: float) -> int:
    if count >= 10:
        return 5
    elif count >= 6:
        return 4
    elif count >= 3:
        return 3
    elif count >= 1:
        return 2
    else:
        return 1


def _m_score(spend: float) -> int:
    if spend >= 2000:
        return 5
    elif spend >= 800:
        return 4
    elif spend >= 300:
        return 3
    elif spend >= 100:
        return 2
    else:
        return 1


def _rfm_segment(r: int, f: int, m: int, score: float) -> str:
    if r >= 4 and f >= 4 and m >= 4:
        return "高价值VIP"
    elif score >= 3.5:
        return "潜力用户"
    elif score >= 2.5:
        return "一般活跃"
    elif score >= 1.8:
        return "沉默用户"
    elif r == 1:
        return "已流失"
    elif score >= 1.0:
        return "流失预警"
    else:
        return "已流失"


def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """计算消费者RFM分数和分层"""
    df = df.copy()

    df["r_score"] = df["last_purchase_days_ago"].apply(_r_score)
    df["f_score"] = df["purchase_count_90d"].apply(_f_score)
    df["m_score"] = df["total_spend_90d"].apply(_m_score)

    df["rfm_score"] = (
        df["r_score"] * 0.35
        + df["f_score"] * 0.35
        + df["m_score"] * 0.30
    ).round(2)

    df["rfm_segment"] = df.apply(
        lambda row: _rfm_segment(row["r_score"], row["f_score"], row["m_score"], row["rfm_score"]),
        axis=1
    )

    return df
