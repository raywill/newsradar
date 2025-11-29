# Hacker News AI 内容插件使用指南

## 概述

Hacker News AI 内容插件是一个专门用于从 Hacker News 筛选 AI/ML 相关内容的数据源插件。该插件会自动从 `https://news.ycombinator.com/news` 获取热门讨论，并智能筛选出与人工智能、机器学习相关的内容。

## 功能特性

- ✅ **智能AI内容筛选**：基于105+个AI关键词进行精确匹配
- ✅ **热门度评分**：包含Hacker News的分数和评论数
- ✅ **多维度标签**：自动提取技术、公司、领域等标签
- ✅ **实时数据**：获取最新的AI技术讨论
- ✅ **标准化格式**：统一的数据结构便于后续处理

## 文件结构

```
src/datasources/blogs/hackernews/
├── __init__.py          # 插件导出
├── plugin.py            # 主要插件实现
```

## AI关键词过滤

插件内置了105个AI相关关键词，包括：

### 技术术语
- `AI`, `machine learning`, `deep learning`, `neural network`
- `transformer`, `GPT`, `LLM`, `language model`
- `computer vision`, `NLP`, `reinforcement learning`

### 知名公司和产品
- `OpenAI`, `Claude`, `Gemini`, `Stable Diffusion`
- `Hugging Face`, `Anthropic`, `Midjourney`

### 具体技术
- `GPT-4`, `ChatGPT`, `BERT`, `DALL-E`
- `fine-tuning`, `prompt engineering`, `chain of thought`

## 配置方法

### 1. 启用插件

在配置文件中添加：

```python
{
    'hackernews': {
        'enabled': True,
        'max_items': 30,
        'timeout': 30,
        'keywords': [],  # 可以添加额外关键词
        'enable_ai_filter': True
    }
}
```

### 2. 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enabled` | bool | `True` | 是否启用插件 |
| `max_items` | int | `30` | 最大抓取文章数 |
| `timeout` | int | `30` | 请求超时时间（秒） |
| `keywords` | list | `[]` | 额外关键词（内置105个AI关键词） |
| `enable_ai_filter` | bool | `True` | 是否启用AI内容过滤 |

## 使用方法

### 1. 直接测试

```bash
# 运行结构测试
python3 test_hackernews_mock.py

# 运行实际测试（需要网络连接）
python3 -c "
import sys
sys.path.insert(0, '.')
from src.datasources.blogs.hackernews.plugin import HackerNewsPlugin

plugin = HackerNewsPlugin({'max_items': 5})
articles = plugin.fetch()
print(f'获取到 {len(articles)} 篇AI相关文章')
for article in articles:
    print(f'{article[\"title\"]} ({article[\"metadata\"][\"score\"]} points)')
"
```

### 2. 集成到系统

```python
from src.datasources.plugin_manager import PluginManager

# 创建插件管理器
manager = PluginManager()

# 获取启用的插件
config = {
    'hackernews': {
        'enabled': True,
        'max_items': 20
    }
}

plugins = manager.get_enabled_plugins(config)

# 获取AI相关内容
hackernews_plugin = next((p for p in plugins if 'hackernews' in p.name), None)
if hackernews_plugin:
    articles = hackernews_plugin.fetch()
    print(f"从Hacker News获取到 {len(articles)} 篇AI相关文章")
```

## 数据格式

每篇文章包含以下字段：

```json
{
    "title": "文章标题",
    "description": "Hacker News 热门讨论: 文章标题 (342 points, 89 comments)",
    "url": "文章链接",
    "source": "hackernews",
    "content_type": "blog_post",
    "published_at": "2025-11-29T10:30:00",
    "metadata": {
        "author": "用户名",
        "tags": ["hackernews", "openai", "gpt", "ai", "tech"],
        "company": "HackerNews",
        "score": 342,
        "comments_count": 89,
        "domain": "openai.com",
        "source_platform": "hackernews"
    }
}
```

## 标签系统

插件会自动为每篇文章添加以下标签：

- **平台标签**: `hackernews`, `tech`
- **技术标签**: `ai`, `gpt`, `transformers`, `nlp` 等
- **公司标签**: `openai`, `anthropic`, `huggingface` 等
- **域名标签**: `openai-com`, `arxiv-org` 等

## 使用示例

### 获取热门AI讨论

```python
plugin = HackerNewsPlugin({
    'max_items': 10,
    'keywords': ['LLM', 'fine-tuning']  # 添加额外关键词
})

articles = plugin.fetch()
for article in articles:
    print(f"🚀 {article['title']}")
    print(f"   🔗 {article['url']}")
    print(f"   ⭐ {article['metadata']['score']} points, {article['metadata']['comments_count']} comments")
    print(f"   🏷️  {', '.join(article['metadata']['tags'])}")
    print()
```

## 故障排除

### 网络连接问题

如果遇到网络连接超时：

1. 检查网络连接
2. 增加 `timeout` 参数值
3. 考虑使用代理

### 内容筛选

如果筛选结果不符合预期：

1. 检查关键词列表是否完整
2. 查看日志输出了解筛选逻辑
3. 可以添加自定义关键词到配置中

### 调试模式

启用详细日志：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 更新日志

- **v1.0.0**: 初始版本，支持AI内容筛选和Hacker News集成
- **v1.0.1**: 优化关键词匹配，增加105个AI相关关键词
- **v1.0.2**: 改进标签提取系统，支持多维度分类