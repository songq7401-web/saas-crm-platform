# SaaS CRM Platform

双层 CRM SaaS 平台，用于管理商户续费风险及消费者分层运营。

## 产品定位

- **Layer 1（Admin视角）**：CRM厂商管理商户续费风险，提供风险评分、CLV预测、SHAP归因、预警中心和挽留策略
- **Layer 2（商户视角）**：商户管理自己的C端消费者，提供RFM分层、生命周期标签、流失预测和分层运营策略

## 项目结构

```
saas-crm-platform/
├── data/
│   ├── merchants.csv          # 10行商户数据
│   └── consumers.csv          # 90行消费者数据
├── layer1_admin/              # Admin分析引擎
│   ├── risk_scorer.py         # 风险评分
│   ├── clv_model.py           # CLV模型
│   ├── shap_explainer.py      # SHAP归因
│   ├── alert_engine.py        # 预警引擎
│   └── retention_strategy.py  # 挽留策略矩阵
├── layer2_merchant/           # 商户分析引擎
│   ├── rfm_engine.py          # RFM分层
│   ├── lifecycle_tagger.py    # 生命周期标签
│   ├── churn_predictor.py     # 流失预测
│   └── segment_strategy.py   # 分层策略
├── config/
│   ├── merchant_config.yaml   # 商户分析配置
│   ├── consumer_config.yaml   # 消费者分析配置
│   └── accounts.yaml          # Mock账号配置
├── dashboard/
│   └── app.py                 # Streamlit Dashboard
├── main.py                    # 批处理分析入口
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行批处理分析

```bash
cd /root/.openclaw/workspace/saas-crm-platform
python3 main.py
```

### 3. 启动 Dashboard

```bash
streamlit run dashboard/app.py --server.port 8501
```

浏览器访问：http://localhost:8501

## 账号说明

| 账号 | 密码 | 角色 |
|------|------|------|
| admin | admin2026 | 管理员（全局商户视图） |
| M001 | shop001 | 优衣坊服装（商户视图） |
| M002 | shop002 | 鲜味火锅（商户视图） |
| M003 | shop003 | 极速配送（商户视图） |
| M004 | shop004 | 美颜护肤坊（商户视图） |
| M005 | shop005 | 悦动健身（商户视图） |
| M006 | shop006 | 晨光书店（商户视图） |
| M007 | shop007 | 云端科技（商户视图） |
| M008 | shop008 | 乐享餐饮（商户视图） |
| M009 | shop009 | 优品百货（商户视图） |
| M010 | shop010 | 星辰影视（商户视图） |

## 核心算法说明

### 风险评分（0~100，分越高越危险）
- 登录活跃度 25%（login_count_30d + last_login_days_ago）
- 功能使用深度 20%（feature_used_count）
- 支付健康 20%（payment_overdue_days）
- NPS满意度 20%（nps_score）
- 工单负担 15%（support_tickets_30d）
- 合同紧迫修正：距今<60天 → 分数×1.2

### RFM分层
- R（最近度）：≤7天=5分，>90天=1分
- F（频次）：≥10次=5分，0次=1分
- M（金额）：≥2000元=5分，<100元=1分
- rfm_score = R×0.35 + F×0.35 + M×0.30

### 挽留策略矩阵（3×3）
| 风险等级\CLV等级 | 高(≥2万) | 中(0.5~2万) | 低(<0.5万) |
|---|---|---|---|
| 高 | P0 CEO介入 | P1 高管电话 | P2 标准流程 |
| 中 | P1 高管关怀 | P2 CSM跟进 | P3 自动化 |
| 低 | P1 VIP关怀 | P3 自动化 | P3 自助服务 |
