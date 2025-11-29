"""
GitHub Trending 插件配置
这个配置完全包含在插件内部，不依赖外部配置
"""

# 插件配置
DEFAULT_CONFIG = {
    'enabled': True,
    'period': 'daily',  # daily, weekly
    'languages': ['python', 'javascript', 'rust', 'typescript'],
    'max_items': 50,
    'timeout': 30,
    'user_agent': 'AI-Radar-Bot/1.0',
    'enable_ai_filter': True  # 是否启用AI内容过滤
}

# GitHub Trending URLs
GITHUB_TRENDING_URLS = {
    'daily': {
        'python': 'https://github.com/trending/python?since=daily',
        'javascript': 'https://github.com/trending/javascript?since=daily',
        'rust': 'https://github.com/trending/rust?since=daily',
        'typescript': 'https://github.com/trending/typescript?since=daily',
    },
    'weekly': {
        'python': 'https://github.com/trending/python?since=weekly',
        'javascript': 'https://github.com/trending/javascript?since=weekly',
        'rust': 'https://github.com/trending/rust?since=weekly',
        'typescript': 'https://github.com/trending/typescript?since=weekly',
    }
}

# AI相关关键词已移至 filters/ai_filter.py