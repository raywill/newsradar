#!/bin/bash
# AI应用雷达 - 一键启动脚本

echo "🚀 AI应用雷达 - 一键启动"
echo "========================"

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装，请先安装Python3"
    exit 1
fi

echo "✅ Python3 已安装: $(python3 --version)"

# 运行本地测试
echo "🔄 启动本地测试环境..."
echo "📊 这将创建测试数据并启动HTTP服务器"
echo "🌐 访问地址: http://localhost:8000"
echo ""

# 直接运行本地测试
python3 local_test.py