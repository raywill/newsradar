#!/usr/bin/env python3
"""
AI应用雷达 - 简化测试
"""

import sys
import os
import sqlite3
from pathlib import Path
from datetime import datetime

# 添加src到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_database():
    """测试数据库"""
    print("🗄️ 测试数据库...")
    
    # 直接测试数据库连接
    db_path = Path("data/newsradar.db")
    
    # 执行schema
    schema_path = Path("src/database/schema.sql")
    if schema_path.exists():
        with open(schema_path, 'r') as f:
            schema = f.read()
        
        conn = sqlite3.connect(db_path)
        conn.executescript(schema)
        conn.commit()
        
        # 测试插入数据
        test_item = (
            'Test AI Project',
            'This is a test AI project',
            'https://github.com/test/test-ai',
            1,  # source_id
            1,  # content_type_id
            'python',
            100,
            20,
            'testuser',
            '["ai", "ml"]',
            datetime.now().isoformat(),
            True
        )
        
        conn.execute("""
            INSERT OR IGNORE INTO items (
                title, description, url, source_id, content_type_id,
                language, stars, forks, author, tags, published_at, is_ai_related
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, test_item)
        conn.commit()
        
        # 查询数据
        cursor = conn.execute("SELECT COUNT(*) as count FROM items")
        count = cursor.fetchone()[0]
        
        conn.close()
        print(f"   ✅ 数据库测试: 插入并查询到 {count} 条数据")
        return True
    
    return False

def test_structure():
    """测试项目结构"""
    print("🏗️ 测试项目结构...")
    
    required_files = [
        'src/database/schema.sql',
        'src/config.py',
        'run.py',
        'requirements.txt',
        'README.md',
        '.github/workflows/crawl-and-deploy.yml'
    ]
    
    all_good = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path}")
            all_good = False
    
    return all_good

def test_config():
    """测试配置"""
    print("⚙️ 测试配置...")
    
    try:
        # 测试配置导入
        sys.path.insert(0, 'src')
        from src.config import DATABASE_PATH, GITHUB_TRENDING_URLS
        
        print(f"   ✅ 数据库路径: {DATABASE_PATH}")
        print(f"   ✅ GitHub配置: {len(GITHUB_TRENDING_URLS)} 个周期")
        
        return True
    except Exception as e:
        print(f"   ❌ 配置测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 AI应用雷达 - 简化系统测试")
    print("=" * 50)
    
    # 确保目录存在
    Path("data").mkdir(exist_ok=True)
    Path("static").mkdir(exist_ok=True)
    Path("logs").mkdir(exist_ok=True)
    
    tests = [
        ("项目结构", test_structure),
        ("配置", test_config),
        ("数据库", test_database),
    ]
    
    passed = 0
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"   ❌ {test_name} 测试异常: {e}")
        print()
    
    print(f"🎯 测试结果: {passed}/{len(tests)} 项通过")
    
    if passed == len(tests):
        print("🎉 核心系统测试通过！")
        print("\n📋 下一步:")
        print("1. 安装依赖: pip install -r requirements.txt")
        print("2. 运行爬虫: python run.py")
        print("3. 启动服务: python run.py --serve")
    else:
        print("⚠️  部分测试失败")

if __name__ == "__main__":
    main()