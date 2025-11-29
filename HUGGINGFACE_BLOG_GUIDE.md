# Hugging Face 博客插件使用指南

## 概述

Hugging Face 博客插件是一个专门用于抓取 Hugging Face 官方中文博客内容的数据源插件。该插件会自动从 `https://huggingface.co/blog/zh` 获取最新的博客文章，并提取相关信息。

## 功能特性

- ✅ 自动抓取 Hugging Face 中文博客文章
- ✅ 智能标签提取（基于文章内容）
- ✅ 支持关键词过滤
- ✅ 多层级解析策略（主要解析 + 备用解析）
- ✅ 标准化数据格式
- ✅ 可配置参数

## 文件结构

```
src/datasources/blogs/huggingface_blog/
├── __init__.py          # 插件导出
├── plugin.py            # 主要插件实现
```

## 配置方法

### 1. 启用插件

在配置文件中添加：

```python
{
    'huggingface_blog': {
        'enabled': True,
        'max_items': 20,
        'timeout': 30,
        'keywords': [
            'AI', 'machine learning', 'transformer', 'model', 'research',
            'robotics', 'leRobot', 'diffusion', 'llm', 'dataset',
            'training', 'fine-tune', 'inference', 'api', 'hub'
        ],
        'enable_ai_filter': True
    }
}
```

### 2. 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enabled` | bool | `True` | 是否启用插件 |
| `max_items` | int | `20` | 最大抓取文章数 |
| `timeout` | int | `30` | 请求超时时间（秒） |
| `keywords` | list | `[...]` | 关键词过滤列表 |
| `enable_ai_filter` | bool | `True` | 是否启用AI内容过滤 |

## 使用方法

### 1. 直接测试

```bash
# 运行结构测试
python3 test_huggingface_mock.py

# 运行实际测试（需要网络连接）
python3 test_huggingface_blog.py
```

### 2. 集成到系统

```python
from src.datasources.plugin_manager import PluginManager

# 创建插件管理器
manager = PluginManager()

# 获取启用的插件
config = {
    'huggingface_blog': {
        'enabled': True,
        'max_items': 10
    }
}

plugins = manager.get_enabled_plugins(config)

# 获取文章
for plugin in plugins:
    if 'huggingface_blog' in plugin.name:
        articles = plugin.fetch()
        print(f"获取到 {len(articles)} 篇文章")
```

## 数据格式

每篇文章包含以下字段：

```json
{
    "title": "文章标题",
    "description": "文章描述",
    "url": "文章链接",
    "source": "huggingface_blog",
    "content_type": "blog_post",
    "published_at": "2025-10-24T00:00:00",
    "metadata": {
        "author": "作者名",
        "tags": ["huggingface", "blog", "ai", "robotics"],
        "company": "HuggingFace",
        "blog_url": "https://huggingface.co/blog/zh"
    }
}
```

## 智能标签

插件会根据文章内容自动提取相关标签：

- **技术领域**: `transformers`, `diffusion-models`, `large-language-models`
- **应用场景**: `robotics`, `computer-vision`, `audio`, `nlp`
- **工具组件**: `datasets`, `pipelines`, `api`, `hub`, `spaces`
- **通用标签**: `huggingface`, `blog`, `ai`, `research`

## 故障排除

### 网络连接问题

如果遇到网络连接超时：

1. 检查网络连接
2. 增加 `timeout` 参数值
3. 考虑使用代理

### 解析失败

如果解析不到文章：

1. 检查目标网站结构是否变化
2. 查看日志输出了解具体错误
3. 备用解析策略会自动启用

### 调试模式

启用详细日志：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 更新日志

- **v1.0.0**: 初始版本，支持基本抓取和解析功能
- **v1.0.1**: 增加智能标签提取和备用解析策略