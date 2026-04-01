#!/usr/bin/env python3
"""
saas-crm-platform 批处理分析入口
运行: python3 main.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
from layer1_admin.risk_scorer import compute_risk_scores
from layer1_admin.clv_model import compute_clv
from layer1_admin.shap_explainer import compute_shap_values
from layer1_admin.alert_engine import generate_alerts
from layer1_admin.retention_strategy import assign_retention_strategy
from layer2_merchant.lifecycle_tagger import tag_lifecycle
from layer2_merchant.rfm_engine import compute_rfm
from layer2_merchant.churn_predictor import predict_churn_risk
from layer2_merchant.segment_strategy import assign_segment_strategy
import yaml
from tabulate import tabulate


def load_config():
    base = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(base, "config/merchant_config.yaml")) as f:
        mc = yaml.safe_load(f)
    with open(os.path.join(base, "config/consumer_config.yaml")) as f:
        cc = yaml.safe_load(f)
    return mc, cc


def main():
    print("=" * 60)
    print("  saas-crm-platform 分析引擎启动")
    print("=" * 60)

    base = os.path.dirname(os.path.abspath(__file__))
    mc, cc = load_config()

    # Layer 1: 商户分析
    merchants = pd.read_csv(os.path.join(base, "data/merchants.csv"))
    merchants = compute_risk_scores(merchants, mc)
    merchants = compute_clv(merchants, mc)
    merchants = compute_shap_values(merchants)
    merchants = assign_retention_strategy(merchants, mc)
    alerts = generate_alerts(merchants)

    print("\n📊 商户风险排行（Top 5）：")
    cols = ["company_name", "plan_type", "risk_score", "risk_level", "clv_estimated", "action_tier"]
    print(tabulate(merchants.sort_values("risk_score", ascending=False)[cols].head(5),
                   headers="keys", tablefmt="rounded_outline", showindex=False))

    print(f"\n⚠️  预警汇总：共 {len(alerts)} 条预警")
    if len(alerts) > 0:
        print(tabulate(alerts[["company_name", "alert_type", "severity", "message"]].head(5),
                       headers="keys", tablefmt="rounded_outline", showindex=False))

    # Layer 2: 消费者分析
    consumers = pd.read_csv(os.path.join(base, "data/consumers.csv"))
    consumers = tag_lifecycle(consumers)
    consumers = compute_rfm(consumers)
    consumers = predict_churn_risk(consumers)
    consumers = assign_segment_strategy(consumers)

    print("\n👥 消费者分层汇总：")
    seg_summary = consumers.groupby("rfm_segment").agg(
        人数=("consumer_id", "count"),
        平均风险分=("consumer_churn_score", "mean"),
        人均消费=("total_spend_90d", "mean")
    ).round(1)
    print(tabulate(seg_summary, headers="keys", tablefmt="rounded_outline"))

    print("\n✅ 分析完成")
    print("=" * 60)
    print("  启动Dashboard: streamlit run dashboard/app.py --server.port 8501")
    print("=" * 60)


if __name__ == "__main__":
    main()
