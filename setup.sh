#!/bin/bash
# AI应用雷达 - 安装和启动脚本

echo "🤖 AI应用雷达 - 安装和启动"
echo "=========================="

# 检查Python版本
python_version=$(python3 --version 2>/dev/null || echo "未安装")
echo "Python版本: $python_version"

# 创建虚拟环境（推荐）
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "🔄 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖..."
pip install -r requirements.txt

# 运行测试
echo "🧪 运行系统测试..."
python3 test_simple.py

# 询问是否运行完整流程
echo ""
echo "🚀 准备运行完整流程..."
read -p "是否现在运行爬虫和网页生成？(y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🔄 运行完整流程..."
    python3 run.py
    
    echo ""
    echo "🌐 启动本地服务器..."
    read -p "是否启动本地服务器？(y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🚀 启动服务器..."
        python3 run.py --serve
    fi
fi

echo ""
echo "✅ 安装完成！"
echo "📋 常用命令:"
echo "  python3 run.py --crawl    # 只运行爬虫"
echo "  python3 run.py --generate # 只生成网页"
echo "  python3 run.py --serve    # 启动本地服务器"
echo "  python3 run.py            # 运行完整流程"