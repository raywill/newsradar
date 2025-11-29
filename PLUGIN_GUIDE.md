# 🔌 插件开发指南

## 架构概述

AI应用雷达采用完全独立的插件架构，每个数据源插件都是自包含的模块。

## 📁 插件目录结构

每个插件应该有独立的目录：

```
src/datasources/{plugin_name}/
├── __init__.py          # 插件入口和元信息
├── plugin.py            # 主插件类
├── config.py            # 插件配置（可选）
├── requirements.txt     # 插件依赖（可选）
└── README.md           # 插件文档（可选）
```

## 🚀 快速创建插件

### 1. 创建插件目录

```bash
mkdir -p src/datasources/my_datasource
cd src/datasources/my_datasource
```

### 2. 创建插件类

创建 `plugin.py`：

```python
"""
我的数据源插件
完全独立的插件实现
"""

from typing import List, Dict, Any
from datetime import datetime

from ..base import BaseDataSource

class MyDataSourcePlugin(BaseDataSource):
    """我的数据源插件"""
    
    def __init__(self, config: Dict[str, Any] = None):
        # 插件内部配置
        self.config = {
            'enabled': True,
            'api_key': None,
            'max_items': 100,
            **(config or {})
        }
        super().__init__("my_datasource", self.config)
    
    def is_enabled(self) -> bool:
        """检查插件是否启用"""
        return self.config.get('enabled', True)
    
    def fetch(self) -> List[Dict[str, Any]]:
        """获取数据"""
        # 实现数据获取逻辑
        items = []
        
        # 示例数据格式
        items.append({
            'title': '示例项目',
            'description': '项目描述',
            'url': 'https://example.com/project',
            'source': 'my_datasource',
            'content_type': 'repository',
            'language': 'python',
            'stars': 100,
            'forks': 20,
            'author': 'author_name',
            'tags': ['ai', 'ml'],
            'published_at': datetime.now().isoformat(),
            'is_ai_related': True
        })
        
        return items
    
    def get_info(self) -> Dict[str, Any]:
        """获取插件信息"""
        return {
            'name': 'my_datasource',
            'version': '1.0.0',
            'description': '我的数据源插件',
            'author': '你的名字',
            'config_schema': {
                'enabled': {'type': 'bool', 'default': True},
                'api_key': {'type': 'str', 'default': None},
                'max_items': {'type': 'int', 'default': 100}
            }
        }
```

### 3. 创建插件入口

创建 `__init__.py`：

```python
"""
我的数据源插件入口
"""

from .plugin import MyDataSourcePlugin

# 插件元信息 - 必须包含
PLUGIN_INFO = {
    'name': 'my_datasource',
    'version': '1.0.0',
    'description': '我的数据源插件描述',
    'author': '你的名字',
    'class': MyDataSourcePlugin
}
```

### 4. 创建配置（可选）

创建 `config.py`：

```python
"""
插件配置
"""

DEFAULT_CONFIG = {
    'enabled': True,
    'api_key': None,
    'max_items': 100,
    'timeout': 30
}

# 其他插件特定配置...
```

## 🔧 插件安装

### 方法1：手动安装

1. 将插件目录复制到 `src/datasources/`
2. 在主配置中启用插件

```python
# src/config.py
PLUGIN_CONFIG = {
    'my_datasource': {
        'enabled': True,
        'api_key': 'your-api-key',
        'max_items': 50
    }
}
```

### 方法2：一键安装脚本

创建安装脚本 `install_plugin.sh`：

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

## 📋 插件开发检查清单

- [ ] 继承 `BaseDataSource` 类
- [ ] 实现 `fetch()` 方法
- [ ] 实现 `is_enabled()` 方法
- [ ] 包含 `PLUGIN_INFO` 字典
- [ ] 数据格式符合标准
- [ ] 包含错误处理
- [ ] 可选：实现 `get_info()` 方法
- [ ] 可选：包含配置验证

## 📊 数据格式标准

每个数据项必须包含：

```python
{
    'title': str,           # 项目标题
    'description': str,     # 项目描述
    'url': str,            # 项目链接
    'source': str,         # 数据源名称
    'content_type': str,   # 内容类型
    'language': str,       # 编程语言（可选）
    'stars': int,          # star数量（可选）
    'forks': int,          # fork数量（可选）
    'author': str,         # 作者（可选）
    'tags': List[str],     # 标签列表（可选）
    'published_at': str,   # 发布时间
    'is_ai_related': bool  # 是否AI相关
}
```

## 🧪 测试插件

创建测试脚本：

```python
# test_plugin.py
import sys
sys.path.insert(0, 'src')

from datasources.plugin_manager import PluginManager

# 测试插件
manager = PluginManager()
plugins = manager.get_enabled_plugins()

for plugin in plugins:
    print(f"测试插件: {plugin.name}")
    items = plugin.fetch_and_normalize()
    print(f"获取 {len(items)} 条数据")
```

## 🚀 发布插件

1. 创建GitHub仓库
2. 包含完整插件目录
3. 提供安装说明
4. 添加示例配置

## 📚 示例插件

查看 `src/datasources/github_trending/` 作为完整示例。