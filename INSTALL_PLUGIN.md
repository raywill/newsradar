# 🔌 插件安装指南

## 新架构特点

✅ **完全独立的插件系统**  
✅ **每个插件自包含配置**  
✅ **无需全局配置依赖**  
✅ **简单的插件注册机制**  

## 📁 插件目录结构

每个插件都是独立的目录：

```
src/datasources/{plugin_name}/
├── plugin.py          # 插件实现类
├── config.py          # 插件内部配置
└── __init__.py        # 插件入口
```

## 🚀 安装新插件

### 方法1：复制安装

1. **下载插件**到独立目录：
   ```bash
   # 示例：安装新的数据源
   cp -r new_datasource_plugin src/datasources/
   ```

2. **启用插件**在配置中：
   ```python
   # src/config.py
   PLUGIN_CONFIG = {
       'new_datasource': {
           'enabled': True,
           'api_key': 'your-key',
           'max_items': 100
       }
   }
   ```

### 方法2：一键安装脚本

创建 `install_plugin.sh`：

```bash
#!/bin/bash
# 安装插件脚本

PLUGIN_NAME=$1
PLUGIN_URL=$2

if [ -z "$PLUGIN_NAME" ] || [ -z "$PLUGIN_URL" ]; then
    echo "用法: ./install_plugin.sh 插件名 插件URL"
    exit 1
fi

echo "🔧 安装插件: $PLUGIN_NAME"

# 克隆插件
git clone $PLUGIN_URL src/datasources/$PLUGIN_NAME

# 安装依赖
if [ -f "src/datasources/$PLUGIN_NAME/requirements.txt" ]; then
    pip install -r src/datasources/$PLUGIN_NAME/requirements.txt
fi

echo "✅ 插件 $PLUGIN_NAME 安装完成"
echo "📋 请编辑 src/config.py 启用插件"
```

## 📋 插件开发模板

### 1. 创建插件目录

```bash
mkdir -p src/datasources/my_datasource
cd src/datasources/my_datasource
```

### 2. 创建插件类 (`plugin.py`)

```python
"""
我的数据源插件
完全独立的插件实现
"""

from typing import List, Dict, Any
from datetime import datetime

from ..base import BaseDataSource
from .config import DEFAULT_CONFIG

class MyDataSourcePlugin(BaseDataSource):
    """我的数据源插件"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = {**DEFAULT_CONFIG, **(config or {})}
        super().__init__("my_datasource", self.config)
    
    def is_enabled(self) -> bool:
        return self.config.get('enabled', True)
    
    def fetch(self) -> List[Dict[str, Any]]:
        """获取数据"""
        # 实现数据获取逻辑
        return [
            {
                'title': '示例项目',
                'description': '项目描述',
                'url': 'https://example.com',
                'source': 'my_datasource',
                'content_type': 'repository',
                'language': 'python',
                'stars': 100,
                'forks': 20,
                'author': 'author',
                'tags': ['ai', 'ml'],
                'published_at': datetime.now().isoformat(),
                'is_ai_related': True
            }
        ]
```

### 3. 创建配置 (`config.py`)

```python
"""
插件配置
"""

DEFAULT_CONFIG = {
    'enabled': True,
    'api_key': None,
    'max_items': 50,
    'timeout': 30
}
```

## 🎯 当前已安装插件

- ✅ **github_trending** - GitHub Trending数据源

## 🧪 测试插件

```bash
# 测试插件系统
python3 -c "
import sys
sys.path.insert(0, 'src')
from src.datasources.plugin_manager import PluginManager

manager = PluginManager()
print('发现插件:', list(manager.get_all_plugins().keys()))
"
```

## 📊 插件配置示例

```python
# src/config.py
PLUGIN_CONFIG = {
    'github_trending': {
        'enabled': True,
        'period': 'daily',
        'languages': ['python', 'javascript', 'rust', 'typescript'],
        'max_items': 50,
        'timeout': 30
    },
    'my_datasource': {
        'enabled': True,
        'api_key': 'your-key',
        'max_items': 100
    }
}
```

## 🚀 快速开始

1. **运行现有插件**:
   ```bash
   python3 run.py
   ```

2. **开发新插件**:
   ```bash
   # 使用模板创建新插件
   cp -r src/datasources/github_trending src/datasources/my_plugin
   # 修改插件内容
   # 添加到配置
   ```

3. **测试插件**:
   ```bash
   python3 local_test.py