"""
HuggingFace Models 插件配置
"""

# 插件配置
DEFAULT_CONFIG = {
    'enabled': True,
    'max_items': 30,
    'timeout': 30,
    'user_agent': 'AI-Radar-Bot/1.0',
    'enable_ai_filter': True,  # 是否启用AI内容过滤（模型通常都与AI相关）
    'model_types': ['text-generation', 'image-classification', 'text-classification', 
                   'question-answering', 'translation', 'summarization', 'fill-mask',
                   'token-classification', 'sentence-similarity', 'feature-extraction'],
    'min_downloads': 100,  # 最小下载量
    'sort_by': 'lastModified',  # lastModified, downloads, likes
    'direction': -1  # -1 表示降序，1 表示升序
}

# HuggingFace API配置
HF_API_BASE = "https://huggingface.co/api"
HF_MODELS_ENDPOINT = f"{HF_API_BASE}/models"

# 模型卡片关键词（用于增强过滤）
MODEL_KEYWORDS = [
    'transformer', 'bert', 'gpt', 'llama', 't5', 'bart', 'roberta',
    'vision', 'multimodal', 'diffusion', 'stable-diffusion', 'clip',
    'embedding', 'vector', 'rag', 'fine-tune', 'pretrained',
    'llm', 'large language model', 'foundation model'
]