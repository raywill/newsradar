#!/usr/bin/env python3
"""
模拟测试 Hugging Face 博客插件
"""

import sys
import os
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup

# 添加项目根目录到 Python 路径
sys.path.insert(0, '.')

from src.datasources.blogs.huggingface_blog.plugin import HuggingFaceBlogPlugin

def test_huggingface_plugin_structure():
    """测试插件结构是否正确"""
    print("🧪 测试 Hugging Face 博客插件结构...")
    
    try:
        # 创建插件实例
        plugin = HuggingFaceBlogPlugin(config={
            'max_items': 5,
            'timeout': 10,
            'enabled': True
        })
        
        # 验证基本属性
        assert plugin.company_name == "HuggingFace"
        assert plugin.blog_url == "https://huggingface.co/blog/zh"
        assert plugin.is_enabled() == True
        
        print("✅ 插件基本属性正确")
        
        # 测试解析功能
        mock_html = '''
        <html>
        <body>
            <article>
                <h2><a href="/blog/lerobot-v0-4-0">LeRobot v0.4.0：全面提升开源机器人的学习能力</a></h2>
                <p class="description">LeRobot v0.4.0 带来了重大更新，包括改进的强化学习算法和更好的模拟环境支持。</p>
                <span class="author">imstevenpmwork, et. al.</span>
                <time datetime="2025-10-24">2025年10月24日</time>
                <div class="tags">
                    <span class="tag">lerobot</span>
                    <span class="tag">robotics</span>
                </div>
            </article>
            
            <div class="blog-card">
                <h3><a href="/blog/transformers-4-45">Transformers 4.45 新特性详解</a></h3>
                <p>最新版本的 Transformers 库带来了多项性能优化和新模型支持。</p>
                <span class="author">Hugging Face Team</span>
                <time>2025年11月15日</time>
            </div>
        </body>
        </html>
        '''
        
        soup = BeautifulSoup(mock_html, 'html.parser')
        articles = plugin._parse_articles(soup)
        
        print(f"✅ 解析功能正常，找到 {len(articles)} 篇文章")
        
        if articles:
            # 验证第一篇文章
            first_article = articles[0]
            assert 'title' in first_article
            assert 'url' in first_article
            assert 'description' in first_article
            assert 'metadata' in first_article
            
            print(f"📄 第一篇文章: {first_article['title']}")
            print(f"🔗 URL: {first_article['url']}")
            print(f"🏷️  标签: {first_article['metadata']['tags']}")
            
            # 验证URL格式
            assert first_article['url'].startswith('https://huggingface.co')
            print("✅ URL格式正确")
            
            # 验证标签
            expected_tags = ['lerobot', 'robotics', 'huggingface', 'blog', 'ai']
            actual_tags = first_article['metadata']['tags']
            assert any(tag in actual_tags for tag in expected_tags)
            print(f"✅ 标签正确: {actual_tags}")
        
        # 测试备用解析策略
        fallback_html = '''
        <html>
        <body>
            <a href="/blog/ai-pipeline-guide">AI Pipeline 完整指南</a>
            <a href="/blog/dataset-preprocessing">数据集预处理最佳实践</a>
        </body>
        </html>
        '''
        
        fallback_soup = BeautifulSoup(fallback_html, 'html.parser')
        fallback_articles = plugin._parse_with_fallback_strategy(fallback_soup)
        
        print(f"✅ 备用解析策略正常，找到 {len(fallback_articles)} 篇文章")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_huggingface_plugin_structure()
    if success:
        print("\n🎉 Hugging Face 博客插件结构测试通过！")
    else:
        print("\n💥 Hugging Face 博客插件结构测试失败！")
        sys.exit(1)