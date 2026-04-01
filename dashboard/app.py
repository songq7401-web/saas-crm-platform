#!/usr/bin/env python3
"""
saas-crm-platform Dashboard
双层 CRM SaaS 平台 - Streamlit 可视化界面

启动: streamlit run dashboard/app.py --server.port 8501
"""

from __future__ import annotations
import sys
import os

# 确保根目录在 Python 路径中
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import yaml

from layer1_admin.risk_scorer import compute_risk_scores
from layer1_admin.clv_model import compute_clv
from layer1_admin.shap_explainer import compute_shap_values
from layer1_admin.alert_engine import generate_alerts
from layer1_admin.retention_strategy import assign_retention_strategy
from layer2_merchant.lifecycle_tagger import tag_lifecycle
from layer2_merchant.rfm_engine import compute_rfm
from layer2_merchant.churn_predictor import predict_churn_risk
from layer2_merchant.segment_strategy import assign_segment_strategy


# ─── 颜色规范（统一标准）────────────────────────────────────
COLOR_HIGH = "#EF4444"   # 高风险
COLOR_MID  = "#F97316"   # 中风险
COLOR_LOW  = "#22C55E"   # 低风险


# ─── 页面配置 ────────────────────────────────────────────────
st.set_page_config(
    page_title="SaaS CRM Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ─── 数据加载（带缓存） ───────────────────────────────────────

@st.cache_data(ttl=300)
def load_accounts():
    with open(os.path.join(ROOT, "config/accounts.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


@st.cache_data(ttl=300)
def load_merchant_config():
    with open(os.path.join(ROOT, "config/merchant_config.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


@st.cache_data(ttl=300)
def load_consumer_config():
    with open(os.path.join(ROOT, "config/consumer_config.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


@st.cache_data(ttl=300)
def load_merchants():
    mc = load_merchant_config()
    df = pd.read_csv(os.path.join(ROOT, "data/merchants.csv"))
    df = compute_risk_scores(df, mc)
    df = compute_clv(df, mc)
    df = compute_shap_values(df)
    df = assign_retention_strategy(df, mc)
    return df


@st.cache_data(ttl=300)
def load_consumers():
    df = pd.read_csv(os.path.join(ROOT, "data/consumers.csv"))
    df = tag_lifecycle(df)
    df = compute_rfm(df)
    df = predict_churn_risk(df)
    df = assign_segment_strategy(df)
    return df


# ─── 认证逻辑 ────────────────────────────────────────────────

def authenticate(username: str, password: str, accounts: dict) -> dict | None:
    """验证账号密码，返回用户信息或None"""
    if username == "admin":
        if accounts.get("admin", {}).get("password") == password:
            return {"role": "admin", "merchant_id": None, "company_name": "管理员"}
    merchants = accounts.get("merchants", {})
    if username in merchants:
        merchant_info = merchants[username]
        if merchant_info.get("password") == password:
            return {
                "role": "merchant",
                "merchant_id": username,
                "company_name": merchant_info.get("company_name", username),
            }
    return None


def show_login():
    """展示登录页 - 深色渐变背景 + 卡片 fadeInUp + 按钮 hover 浮起"""
    st.markdown("""
    <style>
    /* ── 全局深色背景 ── */
    html, body, [data-testid="stAppViewContainer"],
    [data-testid="stAppViewBlockContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #0f172a 100%) !important;
    }
    [data-testid="stHeader"], [data-testid="stToolbar"] {
        background: transparent !important;
    }
    [data-testid="stMainBlockContainer"] {
        padding-top: 0 !important;
    }

    /* ── 登录卡片 ── */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(40px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    .crm-login-wrap {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
        padding: 2rem;
        box-sizing: border-box;
    }
    .crm-login-card {
        animation: fadeInUp 0.65s cubic-bezier(0.22,1,0.36,1) both;
        background: rgba(255,255,255,0.97);
        border-radius: 20px;
        padding: 3rem 2.5rem 2rem;
        width: 100%;
        max-width: 440px;
        box-shadow: 0 24px 64px rgba(0,0,0,0.45), 0 0 0 1px rgba(255,255,255,0.06);
    }
    .crm-login-card h1 {
        color: #1e293b;
        font-size: 1.7rem;
        font-weight: 700;
        margin: 0 0 0.3rem;
    }
    .crm-login-card .slogan {
        color: #64748b;
        font-size: 0.95rem;
        margin-bottom: 1.8rem;
    }
    .crm-login-card hr { border: none; border-top: 1px solid #e2e8f0; margin: 1.2rem 0; }

    /* ── 输入框 ── */
    [data-testid="stTextInput"] input {
        border-radius: 10px !important;
        border: 1.5px solid #4b5563 !important;
        font-size: 0.95rem !important;
        transition: border-color 0.18s, box-shadow 0.18s !important;
        background: #1f2937 !important;
        color: #fff !important;
    }
    [data-testid="stTextInput"] input::placeholder {
        color: #9ca3af !important;
    }
    [data-testid="stTextInput"] input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 3px rgba(99,102,241,0.18) !important;
        background: #111827 !important;
        outline: none !important;
    }

    /* ── 登录按钮 ── */
    [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        letter-spacing: 0.04em !important;
        padding: 0.65rem 0 !important;
        box-shadow: 0 4px 16px rgba(99,102,241,0.4) !important;
        transition: box-shadow 0.2s ease, transform 0.2s ease !important;
    }
    [data-testid="stFormSubmitButton"] > button:hover {
        box-shadow: 0 10px 28px rgba(99,102,241,0.55) !important;
        transform: translateY(-2px) !important;
    }
    [data-testid="stFormSubmitButton"] > button:active {
        transform: translateY(0px) !important;
        box-shadow: 0 3px 10px rgba(99,102,241,0.35) !important;
    }

    /* ── caption 提示文字 ── */
    [data-testid="stCaptionContainer"] p {
        color: #94a3b8 !important;
        font-size: 0.78rem !important;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

    # 垂直居中空间
    st.markdown("<div style='height:6vh'></div>", unsafe_allow_html=True)

    # ── 用 CSS 把整个中间列包成一张卡 ──
    st.markdown("""
    <style>
    /* 把第二列（中间）变成卡片容器 */
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) {
        background: #fff !important;
        border-radius: 20px !important;
        box-shadow: 0 24px 64px rgba(0,0,0,0.45) !important;
        padding: 2.5rem 2rem 1.5rem !important;
        animation: fadeInUp 0.65s cubic-bezier(0.22,1,0.36,1) both !important;
    }
    /* 卡片内标题 */
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) h1,
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) h2 {
        color: #1e293b !important; font-weight: 700 !important;
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) p,
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) label {
        color: #374151 !important;
    }
    /* form 无需额外背景/阴影，融入卡片 */
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) [data-testid="stForm"] {
        background: transparent !important;
        box-shadow: none !important;
        border: none !important;
        padding: 0 !important;
    }
    /* caption */
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) [data-testid="stCaptionContainer"] p {
        color: #94a3b8 !important; font-size: 0.78rem !important; text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:5vh'></div>", unsafe_allow_html=True)

    _, col_mid, _ = st.columns([1, 1.4, 1])
    with col_mid:
        st.markdown("## 📊 SaaS CRM Platform")
        st.markdown("""
        <style>
        @keyframes shimmer {
            0% { background-position: -200% center; }
            100% { background-position: 200% center; }
        }
        .slogan-text {
            background: linear-gradient(90deg, #8b5cf6, #a78bfa, #8b5cf6, #6366f1, #8b5cf6);
            background-size: 200% auto;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            animation: shimmer 3s linear infinite;
            font-size: 0.95rem;
            font-weight: 500;
        }
        </style>
        <div class="slogan-text">智见每一段关系，掌握每一次先机</div>
        """, unsafe_allow_html=True)
        st.divider()

        with st.form("login_form"):
            username = st.text_input("账号", placeholder="输入账号（admin 或 M001~M010）")
            password = st.text_input("密码", type="password", placeholder="输入密码")
            submitted = st.form_submit_button("登 录", use_container_width=True)

            if submitted:
                accounts = load_accounts()
                user_info = authenticate(username, password, accounts)
                if user_info:
                    st.session_state.logged_in = True
                    st.session_state.role = user_info["role"]
                    st.session_state.merchant_id = user_info["merchant_id"]
                    st.session_state.company_name = user_info["company_name"]
                    st.rerun()
                else:
                    st.error("账号或密码错误，请重试")

        st.caption("测试账号：admin / admin2026 | M001 / shop001 ~ M010 / shop010")


# ─── Admin 视图 ──────────────────────────────────────────────

def show_admin_view():
    merchants_df = load_merchants()
    alerts_df = generate_alerts(merchants_df)

    # 顶部导航栏
    col_title, col_refresh, col_logout = st.columns([5, 1, 1])
    with col_title:
        st.markdown("## 🏢 Admin 管理视图 — 商户续费风险管理")
    with col_refresh:
        # Fix #7: 数据刷新按钮
        if st.button("🔄 刷新数据", key="admin_refresh"):
            st.cache_data.clear()
            st.rerun()
    with col_logout:
        if st.button("退出登录", type="secondary"):
            for key in ["logged_in", "role", "merchant_id", "company_name"]:
                st.session_state.pop(key, None)
            st.rerun()

    tab1, tab2, tab3 = st.tabs(["📋 商户总览", "🔍 商户诊断", "⚠️ 预警中心"])

    # ── Tab1: 商户总览 ──────────────────────────────────────
    with tab1:
        high_risk_count = int((merchants_df["risk_level"] == "高").sum())
        total_clv_at_risk = float(merchants_df["clv_at_risk"].sum())
        avg_risk_score = float(merchants_df["risk_score"].mean())

        from datetime import datetime
        today = datetime.today()
        merchants_df_copy = merchants_df.copy()
        merchants_df_copy["contract_end_date"] = pd.to_datetime(merchants_df_copy["contract_end_date"])
        days_to_expiry = (merchants_df_copy["contract_end_date"] - today).dt.days
        expiring_60d = int((days_to_expiry <= 60).sum())

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("🔴 高风险商户数", f"{high_risk_count} 家")
        col2.metric("💰 CLV at Risk 总额", f"{total_clv_at_risk / 10000:.1f} 万元")
        col3.metric("📊 平均风险评分", f"{avg_risk_score:.1f}")
        col4.metric("📅 60天内到期合同", f"{expiring_60d} 份")

        st.divider()

        # Fix #3: 风险等级筛选器（selectbox）
        st.subheader("商户风险列表（按风险分排序）")
        risk_filter = st.selectbox(
            "按风险等级筛选",
            options=["全部", "高", "中", "低"],
            key="admin_tab1_risk_filter",
        )

        display_cols = [
            "merchant_id", "company_name", "plan_type", "monthly_revenue",
            "risk_score", "risk_level", "clv_estimated", "clv_at_risk",
            "action_tier", "contract_end_date"
        ]
        filtered_df = merchants_df if risk_filter == "全部" else merchants_df[merchants_df["risk_level"] == risk_filter]
        display_df = filtered_df.sort_values("risk_score", ascending=False)[display_cols].copy()
        display_df.columns = [
            "商户ID", "公司名称", "套餐类型", "月收入(元)",
            "风险评分", "风险等级", "预计CLV(元)", "CLV风险敞口(元)",
            "策略级别", "合同到期日"
        ]

        def _color_risk(val):
            # Fix #5: 颜色规范统一（浅底色）
            if val == "高":
                return "background-color: #fee2e2"
            elif val == "中":
                return "background-color: #ffedd5"
            return "background-color: #dcfce7"

        styled = display_df.style.map(_color_risk, subset=["风险等级"])
        st.dataframe(styled, use_container_width=True, height=350)

        # Fix #5: 风险等级饼图 - 颜色规范统一
        st.subheader("风险等级分布")
        risk_counts = merchants_df["risk_level"].value_counts().reset_index()
        risk_counts.columns = ["风险等级", "数量"]
        color_map = {"高": COLOR_HIGH, "中": COLOR_MID, "低": COLOR_LOW}
        fig_pie = px.pie(
            risk_counts,
            names="风险等级",
            values="数量",
            color="风险等级",
            color_discrete_map=color_map,
            title="商户风险等级分布",
            hole=0.35,
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig_pie, use_container_width=True)

    # ── Tab2: 商户诊断 ──────────────────────────────────────
    with tab2:
        merchant_options = merchants_df["company_name"].tolist()
        selected_company = st.selectbox("选择商户进行深度诊断", merchant_options)
        row = merchants_df[merchants_df["company_name"] == selected_company].iloc[0]

        # 基础信息 4格
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("套餐类型", row["plan_type"].upper())
        col2.metric("月收入", f"¥{int(row['monthly_revenue']):,}")
        col3.metric("合同到期日", str(row["contract_end_date"])[:10])
        col4.metric("预计CLV", f"¥{int(row['clv_estimated']):,}")

        st.divider()

        col_left, col_right = st.columns([3, 2])

        with col_left:
            st.subheader("🔬 SHAP 风险归因分析")
            shap_data = {
                "维度": ["登录活跃", "功能使用", "支付健康", "客户满意", "工单压力"],
                "贡献值": [
                    row["shap_activity"],
                    row["shap_feature"],
                    row["shap_payment"],
                    row["shap_nps"],
                    row["shap_support"],
                ],
            }
            shap_df = pd.DataFrame(shap_data).sort_values("贡献值")
            # Fix #5: SHAP 颜色规范统一
            colors = [COLOR_HIGH if v > 0 else COLOR_LOW for v in shap_df["贡献值"]]

            fig_shap = go.Figure(go.Bar(
                x=shap_df["贡献值"],
                y=shap_df["维度"],
                orientation="h",
                marker_color=colors,
                text=[f"{v:+.2f}" for v in shap_df["贡献值"]],
                textposition="outside",
            ))
            fig_shap.update_layout(
                title=f"{selected_company} - 风险因子归因（正值=推高风险，负值=降低风险）",
                xaxis_title="SHAP 贡献值",
                yaxis_title="",
                height=320,
                margin=dict(l=20, r=60, t=50, b=30),
            )
            fig_shap.add_vline(x=0, line_dash="dash", line_color="gray", line_width=1)
            st.plotly_chart(fig_shap, use_container_width=True)

        with col_right:
            st.subheader("🎯 挽留策略建议")
            tier_colors_icon = {"P0": "🔴", "P1": "🟠", "P2": "🟡", "P3": "🟢"}
            tier = row["action_tier"]
            tier_icon = tier_colors_icon.get(tier, "⚪")

            # Fix #5: 边框颜色规范统一
            tier_border_color = (
                COLOR_HIGH if tier == "P0" else
                COLOR_MID  if tier == "P1" else
                "#FBBF24"  if tier == "P2" else
                COLOR_LOW
            )

            # Fix #6: 补充流失概率展示
            # 优先取 clv_churn_probability，否则用 risk_score 换算
            if "clv_churn_probability" in row.index and pd.notna(row["clv_churn_probability"]):
                churn_prob = float(row["clv_churn_probability"])
            else:
                churn_prob = float(row["risk_score"]) / 100.0

            churn_prob_color = (
                COLOR_HIGH if churn_prob >= 0.7 else
                COLOR_MID  if churn_prob >= 0.4 else
                COLOR_LOW
            )

            st.markdown(f"""
            <div style="background:#fdf2f8;border-radius:12px;padding:20px;border-left:4px solid {tier_border_color}">
                <h2 style="margin:0;font-size:2.5em;color:#ec4899">{tier_icon} {tier}</h2>
                <p style="color:#ec4899;margin-top:4px;font-weight:500">行动等级</p>
                <hr style="border:none;border-top:1px solid #fbcfe8;margin:12px 0"/>
                <p style="font-size:0.95em;color:#be185d">{row['recommended_action']}</p>
                <p style="color:#db2777;font-size:0.85em;margin-top:8px">
                    ⏰ 建议在 <strong>{int(row['deadline_hours'])} 小时内</strong> 完成行动
                </p>
                <p style="color:#db2777;font-size:0.85em">
                    🎯 主要风险因子：<strong>{row['shap_top_factor']}</strong>
                </p>
                <p style="color:#db2777;font-size:0.85em">
                    💰 CLV风险敞口：<strong>¥{int(row['clv_at_risk']):,}</strong>
                </p>
                <p style="color:#db2777;font-size:0.85em">
                    📉 流失概率：<strong style="color:{churn_prob_color}">{churn_prob:.1%}</strong>
                </p>
            </div>
            """, unsafe_allow_html=True)

    # ── Tab3: 预警中心 ──────────────────────────────────────
    with tab3:
        st.subheader("⚠️ 预警中心")

        alert_types = ["高风险预警", "合同到期预警", "支付逾期预警"]

        # Fix #4: 三类预警各有多少条，用 st.metric 显示在列表上方
        if len(alerts_df) > 0:
            cnt_high    = int((alerts_df["alert_type"] == "高风险预警").sum())
            cnt_expiry  = int((alerts_df["alert_type"] == "合同到期预警").sum())
            cnt_overdue = int((alerts_df["alert_type"] == "支付逾期预警").sum())
        else:
            cnt_high = cnt_expiry = cnt_overdue = 0

        m1, m2, m3 = st.columns(3)
        m1.metric("🔴 高风险预警", f"{cnt_high} 条")
        m2.metric("📅 合同到期预警", f"{cnt_expiry} 条")
        m3.metric("💳 支付逾期预警", f"{cnt_overdue} 条")

        st.divider()

        severity_colors = {"严重": "🔴", "紧急": "🟠", "警告": "🟡"}

        for alert_type in alert_types:
            st.markdown(f"### {alert_type}")
            subset = alerts_df[alerts_df["alert_type"] == alert_type] if len(alerts_df) > 0 else pd.DataFrame()

            if len(subset) == 0:
                st.success("✅ 暂无此类预警")
            else:
                for _, row in subset.iterrows():
                    icon = severity_colors.get(row["severity"], "⚪")
                    # Fix #5: 边框颜色规范统一
                    st.markdown(f"""
                    <div style="background:#fdf2f8;border-radius:8px;padding:12px;margin:6px 0;border-left:3px solid {COLOR_MID}">
                        <strong style="color:#ec4899">{icon} {row['company_name']}</strong>
                        <span style="color:#db2777;font-size:0.85em;margin-left:10px">[{row['severity']}]</span><br/>
                        <span style="font-size:0.9em;color:#be185d">{row['message']}</span><br/>
                        <span style="font-size:0.8em;color:#9d174d">截止时间：{row['deadline']}</span>
                    </div>
                    """, unsafe_allow_html=True)
            st.divider()


# ─── 商户视图 ────────────────────────────────────────────────

def show_merchant_view():
    all_consumers = load_consumers()
    merchant_id = st.session_state.merchant_id
    company_name = st.session_state.company_name

    # 数据隔离：只看自己的消费者
    df = all_consumers[all_consumers["merchant_id"] == merchant_id].copy()

    # 顶部导航
    col_title, col_refresh, col_logout = st.columns([5, 1, 1])
    with col_title:
        st.markdown(f"## 🏪 {company_name} — 消费者运营管理")
    with col_refresh:
        # Fix #7: 数据刷新按钮
        if st.button("🔄 刷新数据", key="merchant_refresh"):
            st.cache_data.clear()
            st.rerun()
    with col_logout:
        if st.button("退出登录", type="secondary"):
            for key in ["logged_in", "role", "merchant_id", "company_name"]:
                st.session_state.pop(key, None)
            st.rerun()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "👥 用户总览", "📊 分层详情", "🚨 流失预警", "🔍 用户诊断", "🔄 行为动线"
    ])

    # ── Tab1: 用户总览 ──────────────────────────────────────
    with tab1:
        total_users = len(df)
        churn_warning_count = int((df["consumer_churn_level"] == "高").sum())
        vip_count = int((df["rfm_segment"] == "高价值VIP").sum())

        # Fix #2: 指标卡顺序修正 → 消费者总数/高价值用户数/流失风险数/平均客单价
        valid_purchasers = df[df["purchase_count_90d"] > 0]
        if len(valid_purchasers) > 0:
            avg_order_value = float(
                (valid_purchasers["total_spend_90d"] / valid_purchasers["purchase_count_90d"]).mean()
            )
        else:
            avg_order_value = 0.0

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("👤 消费者总数",   f"{total_users} 人")
        col2.metric("⭐ 高价值用户数", f"{vip_count} 人")
        col3.metric("🚨 流失风险数",   f"{churn_warning_count} 人")
        col4.metric("💳 平均客单价",   f"¥{avg_order_value:.1f}")

        st.divider()

        # 用户列表
        st.subheader("消费者列表（按流失风险排序）")
        display_cols = [
            "consumer_id", "name", "channel_source",
            "purchase_count_90d", "total_spend_90d",
            "rfm_segment", "lifecycle_stage",
            "consumer_churn_score", "consumer_churn_level",
        ]
        disp = df.sort_values("consumer_churn_score", ascending=False)[display_cols].copy()
        disp.columns = [
            "消费者ID", "姓名", "获客渠道",
            "90天购买次数", "90天消费额(元)",
            "RFM分层", "生命周期",
            "流失风险分", "风险等级",
        ]

        def _color_churn(val):
            # Fix #5: 颜色规范统一
            if val == "高":
                return "background-color: #fee2e2"
            elif val == "中":
                return "background-color: #ffedd5"
            return "background-color: #dcfce7"

        styled = disp.style.map(_color_churn, subset=["风险等级"])
        st.dataframe(styled, use_container_width=True, height=350)

        # RFM分层饼图
        st.subheader("RFM分层分布")
        seg_counts = df["rfm_segment"].value_counts().reset_index()
        seg_counts.columns = ["分层", "人数"]
        color_seq = px.colors.qualitative.Set2
        fig_pie = px.pie(
            seg_counts,
            names="分层",
            values="人数",
            title=f"{company_name} 消费者RFM分层分布",
            color_discrete_sequence=color_seq,
            hole=0.3,
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig_pie, use_container_width=True)

    # ── Tab2: 分层详情 ──────────────────────────────────────
    with tab2:
        # Fix #1: 层级筛选 multiselect
        all_segments = sorted(df["rfm_segment"].unique().tolist()) if len(df) > 0 else []
        selected_segments = st.multiselect(
            "筛选 RFM 层级（默认显示全部）",
            options=all_segments,
            default=all_segments,
            key="tab2_segment_filter",
        )
        df_tab2 = df[df["rfm_segment"].isin(selected_segments)] if selected_segments else df

        st.subheader("RFM 三维散点图")
        if len(df_tab2) > 0:
            fig_scatter = px.scatter(
                df_tab2,
                x="r_score",
                y="f_score",
                size=df_tab2["m_score"] * 10,
                color="rfm_segment",
                hover_data=["name", "total_spend_90d", "rfm_score"],
                title="RFM 散点图（x=最近度, y=频次, 大小=消费金额级别）",
                labels={"r_score": "R 最近度", "f_score": "F 购买频次", "rfm_segment": "分层"},
                color_discrete_sequence=px.colors.qualitative.Set1,
            )
            fig_scatter.update_layout(height=400)
            st.plotly_chart(fig_scatter, use_container_width=True)
        else:
            st.info("当前筛选条件下暂无数据")

        # Fix #1: 各层级人数 + 人均消费条形图
        st.subheader("各层级人数与人均消费")
        if len(df_tab2) > 0:
            seg_stats = df_tab2.groupby("rfm_segment").agg(
                人数=("consumer_id", "count"),
                人均消费=("total_spend_90d", "mean")
            ).reset_index()

            fig_bar = px.bar(
                seg_stats,
                x="rfm_segment",
                y="人数",
                color="人均消费",
                text="人数",
                title="各RFM分层 人数 & 人均消费（颜色深=消费高）",
                color_continuous_scale="Blues",
                labels={"rfm_segment": "RFM 分层", "人数": "人数", "人均消费": "人均消费(元)"},
            )
            fig_bar.update_traces(textposition="outside")
            fig_bar.update_layout(height=380)
            st.plotly_chart(fig_bar, use_container_width=True)

        # Fix #1: 各层级详情表格
        st.subheader("各层级详情表格")
        if len(df_tab2) > 0:
            detail_cols_wanted = [
                "consumer_id", "name", "rfm_segment",
                "r_score", "f_score", "m_score", "rfm_score",
                "total_spend_90d", "purchase_count_90d", "lifecycle_stage",
            ]
            detail_cols_exist = [c for c in detail_cols_wanted if c in df_tab2.columns]
            detail_df = df_tab2[detail_cols_exist].sort_values("rfm_score", ascending=False).copy()
            col_rename = {
                "consumer_id": "消费者ID",
                "name": "姓名",
                "rfm_segment": "RFM分层",
                "r_score": "R分",
                "f_score": "F分",
                "m_score": "M分",
                "rfm_score": "RFM总分",
                "total_spend_90d": "90天消费额(元)",
                "purchase_count_90d": "90天购买次数",
                "lifecycle_stage": "生命周期",
            }
            detail_df = detail_df.rename(columns={k: v for k, v in col_rename.items() if k in detail_df.columns})
            st.dataframe(detail_df, use_container_width=True, height=300)

        # Fix #1: 层级营销策略卡（expander）
        st.subheader("🎯 层级营销策略")
        if len(df_tab2) > 0:
            segments_in_view = sorted(df_tab2["rfm_segment"].unique().tolist())
            for seg in segments_in_view:
                seg_df = df_tab2[df_tab2["rfm_segment"] == seg]
                sample = seg_df.iloc[0]
                seg_count = len(seg_df)

                with st.expander(f"📌 {seg}（{seg_count} 人）", expanded=False):
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.markdown("**📱 触达渠道**")
                        touch = sample.get("touch_channel", "—") if "touch_channel" in sample.index else "—"
                        st.write(touch)

                        st.markdown("**🎁 优惠策略**")
                        offer = sample.get("offer", "—") if "offer" in sample.index else "—"
                        st.write(offer)

                    with col_b:
                        st.markdown("**⏰ 触发时机**")
                        timing = sample.get("timing", "—") if "timing" in sample.index else "—"
                        st.write(timing)

                        st.markdown("**📝 推荐话术**")
                        copy_tmpl = sample.get("copy_template", "—") if "copy_template" in sample.index else "—"
                        st.write(copy_tmpl)

                    # 展示该层级的指标摘要
                    st.divider()
                    mc1, mc2, mc3 = st.columns(3)
                    mc1.metric("平均消费额", f"¥{seg_df['total_spend_90d'].mean():.1f}")
                    mc2.metric("平均购买次数", f"{seg_df['purchase_count_90d'].mean():.1f}")
                    avg_churn = seg_df["consumer_churn_score"].mean() if "consumer_churn_score" in seg_df.columns else 0
                    mc3.metric("平均流失风险分", f"{avg_churn:.1f}")
        else:
            st.info("请在上方选择至少一个层级")

    # ── Tab3: 流失预警 ──────────────────────────────────────
    with tab3:
        st.subheader("🚨 高流失风险用户")
        high_risk = df[df["consumer_churn_level"] == "高"].sort_values("consumer_churn_score", ascending=False)

        if len(high_risk) == 0:
            st.success("🎉 太棒了！当前暂无高流失风险用户，继续保持！")
        else:
            st.warning(f"共 {len(high_risk)} 位用户处于高流失风险，请尽快介入！")
            churn_display_cols_wanted = [
                "consumer_id", "name", "rfm_segment", "consumer_churn_score",
                "touch_channel", "offer", "priority",
                "last_purchase_days_ago", "complaint_count_90d"
            ]
            churn_display_cols = [c for c in churn_display_cols_wanted if c in high_risk.columns]
            churn_display = high_risk[churn_display_cols].copy()
            col_rename_churn = {
                "consumer_id": "消费者ID",
                "name": "姓名",
                "rfm_segment": "RFM分层",
                "consumer_churn_score": "流失风险分",
                "touch_channel": "触达渠道",
                "offer": "优惠策略",
                "priority": "优先级",
                "last_purchase_days_ago": "距上次购买天数",
                "complaint_count_90d": "投诉次数",
            }
            churn_display = churn_display.rename(columns={k: v for k, v in col_rename_churn.items() if k in churn_display.columns})
            st.dataframe(churn_display, use_container_width=True, height=300)

        # Fix #8: 流失风险分布柱状图（高/中/低各多少人）
        st.subheader("📊 流失风险分布")
        if "consumer_churn_level" in df.columns:
            churn_dist = df["consumer_churn_level"].value_counts().reset_index()
            churn_dist.columns = ["风险等级", "人数"]
            # 保证顺序
            level_order = ["高", "中", "低"]
            churn_dist["风险等级"] = pd.Categorical(churn_dist["风险等级"], categories=level_order, ordered=True)
            churn_dist = churn_dist.sort_values("风险等级")

            # Fix #5: 颜色规范统一
            bar_colors = [
                COLOR_HIGH if lvl == "高" else COLOR_MID if lvl == "中" else COLOR_LOW
                for lvl in churn_dist["风险等级"]
            ]

            fig_churn_bar = go.Figure(go.Bar(
                x=churn_dist["风险等级"],
                y=churn_dist["人数"],
                marker_color=bar_colors,
                text=churn_dist["人数"],
                textposition="outside",
            ))
            fig_churn_bar.update_layout(
                title=f"{company_name} 消费者流失风险等级分布",
                xaxis_title="流失风险等级",
                yaxis_title="人数",
                height=350,
                showlegend=False,
                margin=dict(l=20, r=20, t=50, b=30),
            )
            st.plotly_chart(fig_churn_bar, use_container_width=True)
        else:
            st.info("暂无流失风险分级数据")

    # ── Tab4: 用户诊断 ──────────────────────────────────────
    with tab4:
        if len(df) == 0:
            st.warning("暂无消费者数据")
        else:
            user_options = df["name"].tolist()
            selected_user = st.selectbox("选择消费者进行深度诊断", user_options)
            user_row = df[df["name"] == selected_user].iloc[0]

            # 基础信息卡
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("RFM分层",   user_row["rfm_segment"])
            col2.metric("生命周期",   user_row["lifecycle_stage"])
            col3.metric("90天消费",   f"¥{int(user_row['total_spend_90d']):,}")
            col4.metric("流失风险分", f"{user_row['consumer_churn_score']:.1f}")

            st.divider()
            col_left, col_right = st.columns([3, 2])

            with col_left:
                st.subheader("📊 5维度流失归因分析")
                all_df = load_consumers()

                def _get_norm(series, val, reverse=False):
                    mn, mx = series.min(), series.max()
                    if mx == mn:
                        return 0.5
                    norm = (val - mn) / (mx - mn)
                    return 1 - norm if reverse else norm

                recency_contrib  = _get_norm(all_df["last_purchase_days_ago"], user_row["last_purchase_days_ago"]) * 35
                freq_contrib     = _get_norm(all_df["purchase_count_90d"], user_row["purchase_count_90d"], reverse=True) * 25
                monetary_contrib = _get_norm(all_df["total_spend_90d"], user_row["total_spend_90d"], reverse=True) * 20
                cr_val  = user_row["complaint_count_90d"] + user_row["refund_count_90d"]
                all_cr  = all_df["complaint_count_90d"] + all_df["refund_count_90d"]
                cr_contrib     = _get_norm(all_cr, cr_val) * 15
                coupon_contrib = float(user_row["coupon_rate"]) * 5

                contrib_data = pd.DataFrame({
                    "维度": ["最近活跃(35%)", "购买频次(25%)", "消费金额(20%)", "投诉退款(15%)", "优惠依赖(5%)"],
                    "贡献分": [recency_contrib, freq_contrib, monetary_contrib, cr_contrib, coupon_contrib],
                }).sort_values("贡献分")

                # Fix #5: 颜色规范统一
                colors_contrib = [
                    COLOR_HIGH if v > 10 else COLOR_MID if v > 5 else COLOR_LOW
                    for v in contrib_data["贡献分"]
                ]

                fig_user = go.Figure(go.Bar(
                    x=contrib_data["贡献分"],
                    y=contrib_data["维度"],
                    orientation="h",
                    marker_color=colors_contrib,
                    text=[f"{v:.1f}" for v in contrib_data["贡献分"]],
                    textposition="outside",
                ))
                fig_user.update_layout(
                    title=f"{selected_user} - 流失风险归因",
                    xaxis_title="风险贡献分",
                    height=300,
                    margin=dict(l=20, r=60, t=50, b=30),
                )
                st.plotly_chart(fig_user, use_container_width=True)

            with col_right:
                st.subheader("🎯 运营策略建议")
                priority_colors = {
                    "P0": COLOR_HIGH,
                    "P1": COLOR_MID,
                    "P2": "#FBBF24",
                    "P3": COLOR_LOW,
                }
                p_color = priority_colors.get(user_row["priority"], "#888888")

                st.markdown(f"""
                <div style="background:#fdf2f8;border-radius:12px;padding:16px;border-left:4px solid {p_color}">
                    <p style="color:#be185d"><strong style="color:#ec4899">📱 触达渠道</strong><br/>{user_row['touch_channel']}</p>
                    <p style="color:#be185d"><strong style="color:#ec4899">🎁 优惠策略</strong><br/>{user_row['offer']}</p>
                    <p style="color:#be185d"><strong style="color:#ec4899">⏰ 触发时机</strong><br/>{user_row['timing']}</p>
                    <hr style="border:none;border-top:1px solid #fbcfe8;margin:12px 0"/>
                    <p style="font-size:0.9em;color:#ec4899"><strong>📝 推荐话术</strong></p>
                    <p style="font-size:0.85em;color:#9d174d;font-style:italic">{user_row['copy_template']}</p>
                </div>
                """, unsafe_allow_html=True)

    # ── Tab5: 行为动线 ──────────────────────────────────────
    with tab5:
        st.subheader("🔄 生命周期漏斗")
        stage_order = ["新客", "成长", "活跃", "沉默", "流失预警", "已流失"]
        stage_counts = df["lifecycle_stage"].value_counts()
        funnel_data = []
        for stage in stage_order:
            funnel_data.append({
                "stage": stage,
                "count": int(stage_counts.get(stage, 0))
            })
        funnel_df = pd.DataFrame(funnel_data)

        # 颜色规范统一: #EF4444(高风险/流失) #F97316(中风险/预警) #22C55E(低风险/活跃)
        stage_colors = {
            "新客": "#22C55E",      # 绿色 - 新用户
            "成长": "#22C55E",      # 绿色 - 成长中
            "活跃": "#22C55E",      # 绿色 - 活跃用户
            "沉默": "#F97316",      # 橙色 - 沉默预警
            "流失预警": "#EF4444",  # 红色 - 高风险
            "已流失": "#EF4444",    # 红色 - 已流失
        }
        funnel_colors = [stage_colors.get(s, "#9CA3AF") for s in funnel_df["stage"]]

        fig_funnel = go.Figure(go.Funnel(
            y=funnel_df["stage"],
            x=funnel_df["count"],
            textinfo="value+percent initial",
            marker=dict(color=funnel_colors),
        ))
        fig_funnel.update_layout(
            title=f"{company_name} 消费者生命周期漏斗",
            height=420,
        )
        st.plotly_chart(fig_funnel, use_container_width=True)

        # 获客渠道 RFM 均分对比
        st.subheader("📡 获客渠道 RFM 均分对比")
        if len(df) > 0:
            channel_stats = df.groupby("channel_source").agg(
                平均RFM分=("rfm_score", "mean"),
                人数=("consumer_id", "count"),
            ).reset_index()

            fig_channel = px.bar(
                channel_stats,
                x="channel_source",
                y="平均RFM分",
                text="人数",
                color="平均RFM分",
                color_continuous_scale="Teal",
                title="各获客渠道 平均RFM分（文字=人数）",
                labels={"channel_source": "获客渠道", "平均RFM分": "平均RFM分"},
            )
            fig_channel.update_traces(texttemplate="人数: %{text}", textposition="outside")
            fig_channel.update_layout(height=380)
            st.plotly_chart(fig_channel, use_container_width=True)


# ─── 主入口 ──────────────────────────────────────────────────

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    show_login()
else:
    if st.session_state.role == "admin":
        show_admin_view()
    else:
        show_merchant_view()
