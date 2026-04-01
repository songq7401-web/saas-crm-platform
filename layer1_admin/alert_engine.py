"""
alert_engine.py - 商户预警引擎

预警规则：
1. risk_score >= 70 → 高风险预警
2. contract_end_date距今 <= 30天 → 合同到期预警
3. payment_overdue_days > 7 → 支付逾期预警

输出：alert_type, severity, message, deadline
"""

import pandas as pd
from datetime import datetime, timedelta


def generate_alerts(df: pd.DataFrame) -> pd.DataFrame:
    """生成商户预警列表，每个商户可能产生多条预警"""
    today = datetime.today()
    alerts = []

    for _, row in df.iterrows():
        merchant_id = row["merchant_id"]
        company_name = row["company_name"]

        # 1. 高风险预警
        if row["risk_score"] >= 70:
            alerts.append({
                "merchant_id": merchant_id,
                "company_name": company_name,
                "alert_type": "高风险预警",
                "severity": "严重",
                "message": f"风险评分 {row['risk_score']:.1f}，客户流失概率偏高，建议立即介入",
                "deadline": (today + timedelta(hours=24)).strftime("%Y-%m-%d %H:%M"),
            })

        # 2. 合同到期预警
        contract_end = pd.to_datetime(row["contract_end_date"])
        days_to_expiry = (contract_end - today).days
        if 0 <= days_to_expiry <= 30:
            alerts.append({
                "merchant_id": merchant_id,
                "company_name": company_name,
                "alert_type": "合同到期预警",
                "severity": "紧急",
                "message": f"合同将于 {contract_end.strftime('%Y-%m-%d')} 到期（剩余 {days_to_expiry} 天），请尽快跟进续签",
                "deadline": contract_end.strftime("%Y-%m-%d"),
            })
        elif days_to_expiry < 0:
            alerts.append({
                "merchant_id": merchant_id,
                "company_name": company_name,
                "alert_type": "合同到期预警",
                "severity": "严重",
                "message": f"合同已于 {contract_end.strftime('%Y-%m-%d')} 到期（已过期 {abs(days_to_expiry)} 天）",
                "deadline": today.strftime("%Y-%m-%d"),
            })

        # 3. 支付逾期预警
        if row["payment_overdue_days"] > 7:
            alerts.append({
                "merchant_id": merchant_id,
                "company_name": company_name,
                "alert_type": "支付逾期预警",
                "severity": "警告",
                "message": f"账单逾期 {int(row['payment_overdue_days'])} 天，请财务部门跟进催款",
                "deadline": (today + timedelta(hours=48)).strftime("%Y-%m-%d %H:%M"),
            })

    if alerts:
        return pd.DataFrame(alerts)
    else:
        return pd.DataFrame(columns=["merchant_id", "company_name", "alert_type", "severity", "message", "deadline"])
