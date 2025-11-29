"""
AI内容过滤器
判断项目是否与AI相关
"""

from typing import Dict, Any, List
from .base import BaseFilter, FilterResult


class AIContentFilter(BaseFilter):
    """AI内容过滤器
    
    基于关键词匹配判断项目是否与AI相关
    """
    
    def __init__(self, keywords: List[str] = None, enabled: bool = True):
        super().__init__("ai_content", enabled)
        
        # 默认AI关键词
        self.keywords = keywords or [
            'ai', 'rag', 'vector', 'artificial intelligence', 'machine learning', 'ml', 'deep learning', 'dl',
            'neural network', 'transformer', 'gpt', 'llm', 'large language model',
            'computer vision', 'cv', 'nlp', 'natural language processing',
            'reinforcement learning', 'rl', 'generative', 'diffusion',
            'pytorch', 'tensorflow', 'jax', 'huggingface', 'openai',
            'stable diffusion', 'chatgpt', 'bert', 'llama', 'gemini',
            'autonomous', 'robotics', 'vision', 'speech', 'text generation',
            'image generation', 'model', 'training', 'inference'
        ]
        
        # 转换为小写并去重
        self.keywords = list(set(k.lower() for k in self.keywords))
    
    def should_include(self, item: Dict[str, Any]) -> FilterResult:
        """判断项目是否与AI相关"""
        if not self.enabled:
            return FilterResult(True, "过滤器已禁用")
        
        # 组合所有文本字段进行匹配
        text_fields = []
        
        # 添加标题
        if item.get('title'):
            text_fields.append(str(item['title']))
        
        # 添加描述
        if item.get('description'):
            text_fields.append(str(item['description']))
        
        # 添加标签
        tags = item.get('tags', [])
        if tags:
            text_fields.extend(str(tag) for tag in tags)
        
        # 添加语言信息（有时语言本身可能包含AI相关词汇）
        if item.get('language'):
            text_fields.append(str(item['language']))
        
        # 组合所有文本并转为小写
        all_text = ' '.join(text_fields).lower()
        
        # 查找匹配的关键词
        matched_keywords = []
        for keyword in self.keywords:
            if keyword in all_text:
                matched_keywords.append(keyword)
        
        if matched_keywords:
            return FilterResult(
                True, 
                f"匹配到AI关键词: {', '.join(matched_keywords)}",
                {"matched_keywords": matched_keywords}
            )
        else:
            return FilterResult(
                False, 
                "未匹配到AI相关关键词",
                {"checked_fields": text_fields}
            )
    
    def add_keywords(self, keywords: List[str]):
        """添加新的关键词"""
        self.keywords.extend(k.lower() for k in keywords)
        self.keywords = list(set(self.keywords))  # 去重
    
    def remove_keywords(self, keywords: List[str]):
        """移除关键词"""
        keywords_lower = set(k.lower() for k in keywords)
        self.keywords = [k for k in self.keywords if k not in keywords_lower]