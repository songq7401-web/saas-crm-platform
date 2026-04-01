"""
lifecycle_tagger.py - 消费者生命周期标签器

- 新客: first_purchase_date距今<30天
- 成长: 30~90天，purchase_count_90d>1
- 活跃: last_purchase_days_ago<=30 AND purchase_count_90d>=3
- 沉默: last_purchase_days_ago 31~60天
- 流失预警: last_purchase_days_ago 61~90天
- 已流失: last_purchase_days_ago>90天

输出：lifecycle_stage
"""

import pandas as pd
from datetime import datetime


def tag_lifecycle(df: pd.DataFrame) -> pd.DataFrame:
    """为每个消费者打上生命周期标签"""
    df = df.copy()
    today = datetime.today()

    df["first_purchase_date"] = pd.to_datetime(df["first_purchase_date"])
    days_since_first = (today - df["first_purchase_date"]).dt.days

    def _stage(row):
        dsf = (today - row["first_purchase_date"]).days  # 距首购天数
        last = row["last_purchase_days_ago"]
        count = row["purchase_count_90d"]

        # 已流失优先判断（基于last_purchase_days_ago）
        if last > 90:
            return "已流失"
        # 流失预警
        if 61 <= last <= 90:
            return "流失预警"
        # 沉默
        if 31 <= last <= 60:
            return "沉默"
        # 新客：首购距今<30天
        if dsf < 30:
            return "新客"
        # 活跃：最近30天内有购买 且 购买次数≥3
        if last <= 30 and count >= 3:
            return "活跃"
        # 成长：首购30~90天且有多次购买
        if 30 <= dsf <= 90 and count > 1:
            return "成长"
        # 默认活跃
        if last <= 30:
            return "活跃"
        return "成长"

    df["lifecycle_stage"] = df.apply(_stage, axis=1)
    return df
