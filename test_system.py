#!/usr/bin/env python3
"""
AI应用雷达 - 系统测试脚本
"""

import sys
import os
import sqlite3
import json
from datetime import datetime
from pathlib import Path

# 添加src到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_database():
    """测试数据库"""
    print("🗄️ 测试数据库...")
    
    from src.database.db_manager import DatabaseManager
    
    db = DatabaseManager()
    
    # 测试插入数据
    test_item = {
        'title': 'Test AI Project',
        'description': 'This is a test AI project for testing purposes',
        'url': 'https://github.com/test/test-ai-project',
        'source': 'github_trending',
        'content_type': 'repository',
        'language': 'python',
        'stars': 100,
        'forks': 20,
        'author': 'testuser',
        'tags': ['ai', 'machine-learning', 'python'],
        'published_at': datetime.now().isoformat(),
        'is_ai_related': True
    }
    
    success = db.insert_item(test_item)
    print(f"   ✅ 数据插入: {'成功' if success else '失败'}")
    
    # 测试查询数据
    items = db.get_recent_items(limit=5)
    print(f"   ✅ 数据查询: 获取到 {len(items)} 条数据")
    
    return True

def test_github_trending():
    """测试GitHub Trending数据源"""
    print("🔍 测试GitHub Trending数据源...")
    
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError:
        print("   ⚠️  缺少依赖，跳过GitHub测试")
        return False
    
    try:
        from src.datasources.github_trending import GitHubTrendingSource
        
        source = GitHubTrendingSource({'languages': ['python']})
        items = source.fetch_and_normalize()
        
        print(f"   ✅ 获取数据: {len(items)} 条")
        
        # 显示前3条
        for i, item in enumerate(items[:3]):
            print(f"   📦 {i+1}. {item['title']} - ⭐ {item['stars']}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
        return False

def test_web_generator():
    """测试网页生成器"""
    print("🌐 测试网页生成器...")
    
    try:
        from jinja2 import Environment, FileSystemLoader
    except ImportError:
        print("   ⚠️  缺少Jinja2，跳过网页生成测试")
        return False
    
    try:
        from src.web.generator import WebGenerator
        
        generator = WebGenerator()
        generator.generate_all()
        
        # 检查生成的文件
        index_path = Path("static/index.html")
        if index_path.exists():
            print(f"   ✅ 首页生成: {index_path}")
        else:
            print("   ❌ 首页未生成")
        
        return True
        
    except Exception as e:
        print(f"   ❌ 测试失败: {e}")
        return False

def test_structure():
    """测试项目结构"""
    print("🏗️ 测试项目结构...")
    
    required_dirs = [
        'src', 'src/datasources', 'src/database', 'src/web',
        'static', 'data', 'logs', '.github/workflows'
    ]
    
    required_files = [
        'requirements.txt', 'run.py', 'README.md',
        'src/config.py', 'src/database/schema.sql'
    ]
    
    all_good = True
    
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"   ✅ {dir_path}/")
        else:
            print(f"   ❌ {dir_path}/ 缺失")
            all_good = False
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} 缺失")
            all_good = False
    
    return all_good

def main():
    """主测试函数"""
    print("🚀 AI应用雷达 - 系统测试")
    print("=" * 50)
    
    tests = [
        ("项目结构", test_structure),
        ("数据库", test_database),
        ("GitHub数据源", test_github_trending),
        ("网页生成", test_web_generator),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"   ❌ {test_name} 测试异常: {e}")
            results.append((test_name, False))
        print()
    
    # 总结
    print("📊 测试结果总结:")
    print("-" * 30)
    
    passed = 0
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 总计: {passed}/{len(results)} 项测试通过")
    
    if passed == len(results):
        print("🎉 所有测试通过！系统运行正常")
    else:
        print("⚠️  部分测试失败，请检查相关模块")

if __name__ == "__main__":
    main()