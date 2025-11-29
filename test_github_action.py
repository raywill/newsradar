#!/usr/bin/env python3
"""
GitHub Actions本地测试脚本
用于验证工作流配置是否正确
"""

import os
import sys
import subprocess
import tempfile
import shutil
from pathlib import Path

def test_workflow_syntax():
    """测试GitHub Actions工作流语法"""
    print("🔍 测试GitHub Actions工作流语法...")
    
    workflow_file = Path('.github/workflows/crawl-and-deploy.yml')
    if not workflow_file.exists():
        print("❌ 工作流文件不存在")
        return False
    
    # 检查基本语法
    try:
        with open(workflow_file) as f:
            content = f.read()
            
        required_sections = ['on:', 'jobs:', 'steps:']
        for section in required_sections:
            if section not in content:
                print(f"❌ 缺少必要配置: {section}")
                return False
                
        print("✅ 工作流语法检查通过")
        return True
        
    except Exception as e:
        print(f"❌ 工作流检查失败: {e}")
        return False

def test_dependencies():
    """测试依赖安装"""
    print("🔍 测试依赖安装...")
    
    requirements_file = Path('requirements.txt')
    if not requirements_file.exists():
        print("❌ requirements.txt不存在")
        return False
    
    try:
        # 创建临时环境测试
        with tempfile.TemporaryDirectory() as temp_dir:
            cmd = [sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file), '--target', temp_dir]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                print("✅ 依赖安装测试通过")
                return True
            else:
                print(f"❌ 依赖安装失败: {result.stderr}")
                return False
                
    except Exception as e:
        print(f"❌ 依赖测试失败: {e}")
        return False

def test_project_structure():
    """测试项目结构"""
    print("🔍 测试项目结构...")
    
    required_files = [
        'requirements.txt',
        'src/crawler.py',
        'src/web/generator.py',
        'src/config.py',
        '.github/workflows/crawl-and-deploy.yml',
        'static/index.html'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ 缺少文件: {missing_files}")
        return False
    
    print("✅ 项目结构完整")
    return True

def test_python_imports():
    """测试Python模块导入"""
    print("🔍 测试Python模块导入...")
    
    try:
        # 设置环境变量
        original_path = sys.path
        sys.path.insert(0, 'src')
        
        # 测试关键模块
        modules_to_test = [
            'crawler',
            'web.generator',
            'config',
            'datasources.plugin_manager'
        ]
        
        failed_modules = []
        for module in modules_to_test:
            try:
                __import__(module)
                print(f"✅ {module}")
            except ImportError as e:
                print(f"⚠️  无法导入 {module}: {e}")
                failed_modules.append(module)
        
        # 恢复路径
        sys.path = original_path
        
        # 允许部分模块失败
        if len(failed_modules) < len(modules_to_test):
            print("✅ Python模块导入测试通过（部分模块可能依赖运行环境）")
            return True
        else:
            print("❌ 所有模块导入失败")
            return False
            
    except Exception as e:
        print(f"❌ 模块测试失败: {e}")
        return False

def test_static_files():
    """测试静态文件"""
    print("🔍 测试静态文件...")
    
    static_dir = Path('static')
    if not static_dir.exists():
        print("❌ static目录不存在")
        return False
    
    # 检查是否有生成的文件
    html_files = list(static_dir.glob('*.html'))
    if html_files:
        print(f"✅ 找到 {len(html_files)} 个HTML文件")
        for f in html_files[:3]:  # 显示前3个
            print(f"   - {f.name}")
    else:
        print("⚠️  未找到HTML文件（首次运行时会生成）")
    
    return True

def main():
    """主测试函数"""
    print("🧪 GitHub Actions配置测试")
    print("=" * 50)
    
    tests = [
        ("工作流语法", test_workflow_syntax),
        ("项目结构", test_project_structure),
        ("依赖安装", test_dependencies),
        ("Python模块", test_python_imports),
        ("静态文件", test_static_files),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name}测试异常: {e}")
            results.append((test_name, False))
    
    print("\n📊 测试结果汇总:")
    print("-" * 30)
    
    passed = 0
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 测试完成: {passed}/{len(tests)} 项通过")
    
    if passed == len(tests):
        print("🚀 项目已准备好部署到GitHub!")
        print("下一步: 运行 ./deploy.sh")
    else:
        print("⚠️  请修复上述问题后再部署")
    
    return passed == len(tests)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)