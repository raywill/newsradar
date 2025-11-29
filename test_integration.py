#!/usr/bin/env python3
"""
集成测试脚本 - 测试HuggingFace Models插件集成
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from src.datasources.plugin_manager import PluginManager
from src.config import DATABASE_PATH
from src.database.db_manager import DatabaseManager
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_plugin_discovery():
    """测试插件发现"""
    print("=== 测试插件发现 ===")
    
    pm = PluginManager()
    plugins = pm.list_plugins()
    
    print(f"发现 {len(plugins)} 个插件:")
    for plugin in plugins:
        print(f"  - {plugin['name']}: {plugin['description']} (v{plugin['version']})")
    
    expected_plugins = ['github_trending', 'huggingface_models']
    for plugin_name in expected_plugins:
        if plugin_name in [p['name'] for p in plugins]:
            print(f"✅ {plugin_name} 插件已注册")
        else:
            print(f"❌ {plugin_name} 插件未找到")
    
    return len(plugins) >= 2

def test_huggingface_plugin():
    """测试HuggingFace插件"""
    print("\n=== 测试HuggingFace插件 ===")
    
    pm = PluginManager()
    hf_plugin_class = pm.get_plugin('huggingface_models')
    
    if not hf_plugin_class:
        print("❌ HuggingFace插件未找到")
        return False
    
    # 测试插件实例化
    try:
        plugin = hf_plugin_class({
            'max_items': 3,
            'min_downloads': 100,
            'timeout': 10
        })
        
        if plugin.is_enabled():
            print("✅ HuggingFace插件已启用")
            
            # 测试获取数据（使用小配置避免网络问题）
            print("正在获取模型数据...")
            models = plugin.fetch()
            
            if models:
                print(f"✅ 成功获取 {len(models)} 个模型")
                for model in models[:2]:
                    print(f"  - {model['title']} by {model['author']}")
            else:
                print("⚠️  未获取到模型数据（可能是网络问题）")
            
            return True
        else:
            print("❌ HuggingFace插件被禁用")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_enabled_plugins():
    """测试启用的插件"""
    print("\n=== 测试启用的插件 ===")
    
    pm = PluginManager()
    enabled_plugins = pm.get_enabled_plugins()
    
    print(f"启用的插件数量: {len(enabled_plugins)}")
    for plugin in enabled_plugins:
        print(f"  - {plugin.name}")
    
    return len(enabled_plugins) >= 1

def test_database_integration():
    """测试数据库集成"""
    print("\n=== 测试数据库集成 ===")
    
    try:
        db = DatabaseManager()
        
        # 测试数据库连接
        print(f"✅ 数据库路径: {DATABASE_PATH}")
        
        # 测试获取最近项目
        recent_items = db.get_recent_items(limit=5)
        print(f"数据库中已有 {len(recent_items)} 个项目")
        
        return True
    except Exception as e:
        print(f"❌ 数据库测试失败: {e}")
        return False

def test_full_workflow():
    """测试完整工作流"""
    print("\n=== 测试完整工作流 ===")
    
    try:
        pm = PluginManager()
        enabled_plugins = pm.get_enabled_plugins()
        
        total_items = 0
        for plugin in enabled_plugins:
            print(f"正在运行 {plugin.name}...")
            items = plugin.fetch()
            total_items += len(items)
            print(f"  - 获取 {len(items)} 个项目")
        
        print(f"✅ 总共获取 {total_items} 个项目")
        return True
        
    except Exception as e:
        print(f"❌ 工作流测试失败: {e}")
        return False

def main():
    """运行所有集成测试"""
    print("🚀 开始集成测试...\n")
    
    tests = [
        test_plugin_discovery,
        test_huggingface_plugin,
        test_enabled_plugins,
        test_database_integration,
        test_full_workflow
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ 测试异常: {e}")
    
    print(f"\n=== 集成测试结果 ===")
    print(f"通过: {passed}/{total} 个测试")
    
    if passed == total:
        print("🎉 所有集成测试通过！系统已就绪")
    else:
        print("⚠️  部分测试失败，请检查配置和网络连接")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)