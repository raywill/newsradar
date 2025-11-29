# HuggingFace Models 数据源插件

## 功能概述

这个插件从 HuggingFace Model Hub 获取最新发布的 AI 模型信息，包括：
- 模型名称和描述
- 下载量和点赞数
- 模型类型和标签
- 作者信息
- 模型卡片链接

## 安装方法

1. 将本目录复制到 `src/datasources/huggingface_models/`
2. 在主程序中注册此插件

## 配置选项

```python
config = {
    'enabled': True,  # 是否启用插件
    'max_items': 30,  # 最大获取数量
    'timeout': 30,    # 请求超时时间（秒）
    'model_types': [  # 模型类型过滤
        'text-generation', 'image-classification', 'text-classification',
        'question-answering', 'translation', 'summarization', 'fill-mask',
        'token-classification', 'sentence-similarity', 'feature-extraction'
    ],
    'min_downloads': 100,  # 最小下载量
    'sort_by': 'lastModified',  # 排序字段：lastModified, downloads, likes
    'enable_ai_filter': True  # 是否启用AI内容过滤
}
```

## 数据格式

每个模型包含以下信息：

```json
{
    "title": "模型名称",
    "description": "模型描述",
    "url": "https://huggingface.co/组织/模型名称",
    "source": "huggingface_models",
    "content_type": "model",
    "language": "python",
    "stars": 点赞数,
    "forks": 0,
    "author": "模型作者",
    "tags": ["标签列表"],
    "published_at": "创建时间",
    "is_ai_related": true,
    "metadata": {
        "model_id": "完整模型ID",
        "downloads": 下载量,
        "likes": 点赞数,
        "last_modified": "最后修改时间",
        "size_bytes": 模型大小
    }
}
```

## API限制

- HuggingFace API 有速率限制，建议合理设置 `max_items`
- 免费API无需认证，但有请求频率限制
- 建议设置 `min_downloads` 避免获取低质量模型

## 使用示例

```python
from src.datasources.huggingface_models.plugin import HuggingFaceModelsPlugin

# 使用默认配置
plugin = HuggingFaceModelsPlugin()
models = plugin.fetch()

# 自定义配置
config = {
    'max_items': 50,
    'min_downloads': 1000,
    'model_types': ['text-generation', 'image-classification']
}
plugin = HuggingFaceModelsPlugin(config)
models = plugin.fetch()