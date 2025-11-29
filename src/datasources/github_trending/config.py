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
    'user_agent': 'AI-Radar-Bot/1.0'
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

# AI相关关键词
AI_KEYWORDS = [
    'ai', 'rag', 'vector', 'artificial intelligence', 'machine learning', 'ml', 'deep learning', 'dl',
    'neural network', 'transformer', 'gpt', 'llm', 'large language model',
    'computer vision', 'cv', 'nlp', 'natural language processing',
    'reinforcement learning', 'rl', 'generative', 'diffusion',
    'pytorch', 'tensorflow', 'jax', 'huggingface', 'openai',
    'stable diffusion', 'chatgpt', 'bert', 'llama', 'gemini',
    'autonomous', 'robotics', 'vision', 'speech', 'text generation',
    'image generation', 'model', 'training', 'inference'
]