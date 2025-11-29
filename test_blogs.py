#!/usr/bin/env python3
"""
博客插件测试脚本
测试所有博客插件的集成
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from src.datasources.plugin_manager import PluginManager
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_blog_plugins():
    """测试所有博客插件"""
    print("=== 测试博客插件 ===")
    
    pm = PluginManager()
    
    # 期望的博客插件
    expected_blogs = [
        'anthropic_blog'
    ]
    
    all_plugins = pm.list_plugins()
    blog_plugins = [p for p in all_plugins if 'blog' in p['name']]
    
    print(f"发现的博客插件: {len(blog_plugins)}")
    for plugin in blog_plugins:
        print(f"  - {plugin['name']}: {plugin['description']}")
    
    # 检查是否都注册了
    missing = []
    for blog in expected_blogs:
        if not any(p['name'] == blog for p in blog_plugins):
            missing.append(blog)
    
    if missing:
        print(f"❌ 缺失插件: {missing}")
        return False
    else:
        print("✅ 所有博客插件已注册")
        return True

def test_individual_blog(blog_name: str):
    """测试单个博客插件"""
    print(f"\n=== 测试 {blog_name} ===")
    
    pm = PluginManager()
    blog_class = pm.get_plugin(blog_name)
    
    if not blog_class:
        print(f"❌ {blog_name} 插件未找到")
        return False
    
    try:
        plugin = blog_class({'max_items': 2, 'timeout': 5})
        
        if plugin.is_enabled():
            print(f"✅ {blog_name} 插件已启用")
            
            # 测试插件信息
            info = plugin.get_info()
            print(f"  版本: {info['version']}")
            print(f"  描述: {info['description']}")
            
            return True
        else:
            print(f"❌ {blog_name} 插件被禁用")
            return False
            
    except Exception as e:
        print(f"❌ {blog_name} 测试失败: {e}")
        return False

def test_blog_workflow():
    """测试博客工作流"""
    print("\n=== 测试博客工作流 ===")
    
    pm = PluginManager()
    enabled_plugins = pm.get_enabled_plugins()
    
    blog_plugins = [p for p in enabled_plugins if 'blog' in p.name]
    
    print(f"启用的博客插件: {len(blog_plugins)}")
    
    total_articles = 0
    for plugin in blog_plugins:
        print(f"  正在测试 {plugin.name}...")
        try:
            articles = plugin.fetch()
            total_articles += len(articles)
            print(f"    获取 {len(articles)} 篇文章")
        except Exception as e:
            print(f"    失败: {e}")
    
    print(f"✅ 总共获取 {total_articles} 篇文章")
    return True

def main():
    """运行所有博客测试"""
    print("🚀 开始博客插件测试...\n")
    
    tests = [
        test_blog_plugins,
        lambda: test_individual_blog('openai_blog'),
        lambda: test_individual_blog('anthropic_blog'),
        lambda: test_individual_blog('google_blog'),
        lambda: test_individual_blog('meta_blog'),
        lambda: test_individual_blog('mistral_blog'),
        lambda: test_individual_blog('xai_blog'),
        test_blog_workflow
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ 测试异常: {e}")
    
    print(f"\n=== 博客插件测试结果 ===")
    print(f"通过: {passed}/{total} 个测试")
    
    if passed == total:
        print("🎉 所有博客插件测试通过！")
    else:
        print("⚠️  部分测试失败")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)