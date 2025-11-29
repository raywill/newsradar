#!/bin/bash
# 本地测试脚本 - 快速测试HuggingFace Models插件集成

echo "🚀 开始本地测试..."

# 设置Python路径
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "📋 步骤1: 检查插件文件"
if [ -d "src/datasources/huggingface_models" ]; then
    echo -e "${GREEN}✅ HuggingFace插件目录存在${NC}"
else
    echo -e "${RED}❌ HuggingFace插件目录不存在${NC}"
    exit 1
fi

echo "📋 步骤2: 测试插件发现"
python3 -c "
from src.datasources.plugin_manager import PluginManager
pm = PluginManager()
plugins = pm.list_plugins()
print('发现的插件:')
for p in plugins:
    print(f'  - {p[\"name\"]}: {p[\"description\"]}')
print(f'总计: {len(plugins)} 个插件')
"

echo "📋 步骤3: 测试HuggingFace插件功能"
python3 -c "
from src.datasources.plugin_manager import PluginManager
import sys

pm = PluginManager()
hf_class = pm.get_plugin('huggingface_models')
if hf_class:
    plugin = hf_class({'max_items': 2, 'min_downloads': 50, 'timeout': 5})
    if plugin.is_enabled():
        print('✅ HuggingFace插件已启用')
        try:
            models = plugin.fetch()
            print(f'获取到 {len(models)} 个模型')
            for m in models:
                print(f'  - {m[\"title\"]} ({m[\"author\"]}) - {m[\"metadata\"][\"downloads\"]} downloads')
        except Exception as e:
            print(f'⚠️  网络问题: {e}')
    else:
        print('❌ HuggingFace插件被禁用')
else:
    print('❌ HuggingFace插件未注册')
    sys.exit(1)
"

echo "📋 步骤4: 运行完整集成测试"
python3 test_integration.py

echo "🎉 本地测试完成！"
echo ""
echo "📚 使用说明:"
echo "1. 运行完整测试: ./local_test.sh"
echo "2. 单独测试插件: python3 -c 'from src.datasources.plugin_manager import PluginManager; pm = PluginManager(); print(pm.list_plugins())'"
echo "3. 查看数据库: python3 -c 'from src.database.db_manager import DatabaseManager; db = DatabaseManager(); print(f\"数据库中有 {len(db.get_recent_items())} 个项目\")'"
echo "4. 运行主程序: python3 run.py"