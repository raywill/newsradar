#!/bin/bash

# 🚀 NewsRadar GitHub部署脚本
# 一键部署到GitHub并启用GitHub Pages

set -e

echo "🤖 NewsRadar GitHub部署脚本"
echo "================================"

# 检查git是否已配置
if ! git config --get user.name > /dev/null 2>&1; then
    echo "❌ 请先配置git用户信息:"
    echo "   git config --global user.name 'Your Name'"
    echo "   git config --global user.email 'your.email@example.com'"
    exit 1
fi

# 检查是否已初始化git仓库
if [ ! -d ".git" ]; then
    echo "📁 初始化git仓库..."
    git init
    git branch -M main
fi

# 检查远程仓库
if ! git remote get-url origin > /dev/null 2>&1; then
    echo "🔗 请添加GitHub远程仓库:"
    echo "   git remote add origin https://github.com/YOUR_USERNAME/newsradar.git"
    echo "   然后重新运行此脚本"
    exit 1
fi

# 检查文件状态
echo "📊 检查项目状态..."
if [ -n "$(git status --porcelain)" ]; then
    echo "📋 发现未提交的更改:"
    git status --short
    read -p "是否继续提交这些更改? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git add .
        git commit -m "准备部署: $(date '+%Y-%m-%d %H:%M:%S')"
    else
        echo "❌ 请先处理未提交的更改"
        exit 1
    fi
fi

# 推送到GitHub
echo "🚀 推送到GitHub..."
git push -u origin main

echo "✅ 代码推送完成！"
echo ""
echo "📋 初始化GitHub Pages..."

# 检查并初始化gh-pages分支
if ! git branch -a | grep -q "gh-pages"; then
    echo "🔄 创建gh-pages分支..."
    if [ -f "init_gh_pages.sh" ]; then
        ./init_gh_pages.sh
    else
        echo "⚠️  init_gh_pages.sh 脚本未找到，请手动创建gh-pages分支"
    fi
else
    echo "✅ gh-pages分支已存在"
fi

echo ""
echo "📋 完成部署:"
echo "1. 访问 https://github.com/$(git remote get-url origin | sed 's/.*github.com[:\/]\(.*\)\.git/\1/')"
echo "2. 进入 Settings → Pages"
echo "3. 选择 Deploy from a branch"
echo "4. 选择 gh-pages 分支"
echo "5. 保存设置"
echo "6. 进入 Actions 页面，手动触发 '爬取数据并部署' 工作流"
echo "7. 等待工作流完成（约5-10分钟）"
echo "8. 访问生成的GitHub Pages URL"
echo ""
echo "🔄 工作流将自动运行:"
echo "- 每天8:00和20:00（北京时间）自动爬取"
echo "- 推送代码时自动更新"
echo "- 可手动触发 Actions → 爬取数据并部署"
echo ""
echo "📖 详细指南: 查看 DEPLOY_GUIDE.md"