"""
retention_strategy.py - 商户挽留策略矩阵

3×3矩阵（风险等级 × CLV等级）：
- CLV分级：高≥20000 / 中5000~20000 / 低<5000
- P0: CEO直接介入+专属顾问（高风险+高CLV）
- P1: 高管电话+专属CSM
- P2: 标准流程+健康检查
- P3: 自动化培育/自助服务

输出：action_tier, recommended_action, deadline_hours
"""

import pandas as pd


# 策略矩阵：(risk_level, clv_level) → (tier, action)
STRATEGY_MATRIX = {
    ("高", "高"): ("P0", "CEO直接电话拜访 + 指派专属顾问，制定个性化续约方案，1对1服务承诺"),
    ("高", "中"): ("P1", "高管电话沟通 + 指派专属CSM，深度调研痛点，提供定制解决方案"),
    ("高", "低"): ("P2", "客户成功经理主动联系，标准挽留流程，健康检查+使用培训"),
    ("中", "高"): ("P1", "高管电话关怀 + 专属CSM跟进，提供升级服务或增值权益"),
    ("中", "中"): ("P2", "客户成功经理跟进，标准健康检查，提供最佳实践分享"),
    ("中", "低"): ("P3", "自动化邮件/产品内提示，推送使用教程和成功案例"),
    ("低", "高"): ("P1", "定期高管关怀，VIP优先服务，邀请参与产品共创和Beta测试"),
    ("低", "中"): ("P3", "自动化健康邮件，定期产品更新推送，邀请参与用户社群"),
    ("低", "低"): ("P3", "自助服务资源，自动化引导，产品内使用提示"),
}

DEADLINE_MAP = {
    "P0": 24,
    "P1": 48,
    "P2": 72,
    "P3": 168,
}


def _clv_level(clv: float, config: dict) -> str:
    thresholds = config.get("retention_strategy", {}).get("clv_thresholds", {"high": 20000, "medium": 5000})
    if clv >= thresholds["high"]:
        return "高"
    elif clv >= thresholds["medium"]:
        return "中"
    else:
        return "低"


def assign_retention_strategy(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """根据风险等级和CLV等级分配挽留策略"""
    df = df.copy()

    df["clv_level"] = df["clv_estimated"].apply(lambda v: _clv_level(v, config))

    tiers = []
    actions = []
    deadlines = []

    for _, row in df.iterrows():
        key = (row["risk_level"], row["clv_level"])
        tier, action = STRATEGY_MATRIX.get(key, ("P3", "自助服务资源，自动化引导"))
        tiers.append(tier)
        actions.append(action)
        deadlines.append(DEADLINE_MAP[tier])

    df["action_tier"] = tiers
    df["recommended_action"] = actions
    df["deadline_hours"] = deadlines

    return df
