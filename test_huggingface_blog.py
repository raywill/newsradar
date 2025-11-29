#!/usr/bin/env python3
"""
测试 Hugging Face 博客插件
"""

import sys
import os
import logging

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.datasources.blogs.huggingface_blog.plugin import HuggingFaceBlogPlugin

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_huggingface_blog():
    """测试 Hugging Face 博客插件"""
    print("🧪 测试 Hugging Face 博客插件...")
    
    try:
        # 创建插件实例
        plugin = HuggingFaceBlogPlugin(config={
            'max_items': 10,
            'timeout': 30,
            'enabled': True
        })
        
        print(f"🔗 目标URL: {plugin.blog_url}")
        print(f"🏢 公司名称: {plugin.company_name}")
        
        # 获取文章
        print("📡 正在获取文章...")
        articles = plugin.fetch()
        
        print(f"✅ 成功获取 {len(articles)} 篇文章")
        
        if articles:
            print("\n📋 文章列表:")
            print("-" * 80)
            
            for i, article in enumerate(articles[:5], 1):  # 只显示前5篇
                print(f"{i}. {article['title']}")
                print(f"   URL: {article['url']}")
                print(f"   描述: {article['description'][:100]}...")
                print(f"   标签: {', '.join(article['metadata']['tags'])}")
                print(f"   发布时间: {article['published_at']}")
                print()
        else:
            print("❌ 未获取到任何文章")
            
        return len(articles) > 0
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_huggingface_blog()
    if success:
        print("🎉 Hugging Face 博客插件测试通过！")
    else:
        print("💥 Hugging Face 博客插件测试失败！")
        sys.exit(1)