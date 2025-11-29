#!/bin/bash
# 一键测试所有插件

echo "🚀 开始全面测试..."

# 设置Python路径
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

echo "📋 步骤1: 测试博客插件"
python3 test_blogs.py

echo "📋 步骤2: 测试HuggingFace插件"
python3 -c "
from src.datasources.plugin_manager import PluginManager
pm = PluginManager()
hf = pm.get_plugin('huggingface_models')
if hf:
    plugin = hf({'max_items': 1, 'timeout': 3})
    print('✅ HuggingFace插件正常')
else:
    print('❌ HuggingFace插件异常')
"

echo "📋 步骤3: 查看所有插件"
python3 -c "
from src.datasources.plugin_manager import PluginManager
pm = PluginManager()
plugins = pm.list_plugins()
print('所有插件:')
for p in plugins:
    print(f'  - {p[\"name\"]}: {p[\"description\"]}')
print(f'总计: {len(plugins)} 个插件')
"

echo "🎉 测试完成！"
echo ""
echo "📚 使用说明:"
echo "1. 运行博客测试: python3 test_blogs.py"
echo "2. 运行主程序: python3 run.py"
echo "3. 查看插件列表: python3 -c 'from src.datasources.plugin_manager import PluginManager; print([p[\"name\"] for p in PluginManager().list_plugins()])'"