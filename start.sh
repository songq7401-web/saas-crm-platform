#!/bin/bash
# ============================================
# SaaS CRM Platform — 一键启动脚本 (Mac)
# ============================================

set -e

echo ""
echo "🚀 SaaS CRM Platform 启动中..."
echo ""

# 检查 Python 版本
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✅ Python 版本: $PYTHON_VERSION"

# 检查是否有 pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ 未找到 pip3，请先安装 Python 3.10+"
    exit 1
fi

# 安装依赖
echo ""
echo "📦 安装依赖包..."
pip3 install -r requirements.txt -q
echo "✅ 依赖安装完成"

# 生成数据（如果没有的话）
echo ""
echo "📊 初始化数据..."
python3 main.py > /dev/null 2>&1 && echo "✅ 数据初始化完成" || echo "⚠️ 数据初始化跳过（已存在）"

# 启动 Dashboard
echo ""
echo "🌐 启动 Dashboard..."
echo "   地址: http://localhost:8501"
echo ""
echo "   测试账号:"
echo "   Admin:    admin    / admin2026"
echo "   商户M001: M001     / shop001"
echo "   商户M002: M002     / shop002"
echo "   (M001~M010 / shop001~shop010)"
echo ""
echo "   按 Ctrl+C 停止服务"
echo ""

streamlit run dashboard/app.py --server.port 8501
