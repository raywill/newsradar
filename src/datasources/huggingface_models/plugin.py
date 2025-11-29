"""
HuggingFace Models 数据源插件
获取最新的HuggingFace模型发布信息
"""

import requests
from typing import List, Dict, Any
from datetime import datetime
import logging
from urllib.parse import urlencode

from ..base import BaseDataSource
from .config import DEFAULT_CONFIG, HF_MODELS_ENDPOINT, MODEL_KEYWORDS
from ...filters.filter_manager import FilterManager
from ...filters.ai_filter import AIContentFilter

logger = logging.getLogger(__name__)


class HuggingFaceModelsPlugin(BaseDataSource):
    """HuggingFace Models 数据源插件
    
    从HuggingFace API获取最新的模型发布信息
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        # 使用插件内部配置，支持外部覆盖
        self.config = {**DEFAULT_CONFIG, **(config or {})}
        super().__init__("huggingface_models", self.config)
        
        # 初始化HTTP会话
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.config.get('user_agent', 'AI-Radar-Bot/1.0'),
            'Accept': 'application/json'
        })
        
        # 初始化过滤器
        self.filter_manager = FilterManager()
        if self.config.get('enable_ai_filter', True):
            # 使用专门针对模型的关键词
            ai_filter = AIContentFilter(keywords=MODEL_KEYWORDS)
            self.filter_manager.add_filter(ai_filter)
    
    def is_enabled(self) -> bool:
        """检查插件是否启用"""
        return self.config.get('enabled', True)
    
    def fetch(self) -> List[Dict[str, Any]]:
        """获取HuggingFace最新模型数据"""
        try:
            models = self._fetch_models()
            
            # 应用过滤器（入库前过滤）
            if self.filter_manager.filters:
                filtered_models = self.filter_manager.filter_items(models)
                logger.info(f"HuggingFace过滤后: {len(models)} -> {len(filtered_models)} 个模型")
                return filtered_models
            
            return models
            
        except Exception as e:
            logger.error(f"获取HuggingFace模型失败: {e}")
            return []
    
    def _fetch_models(self) -> List[Dict[str, Any]]:
        """从HuggingFace API获取模型列表"""
        params = self._build_query_params()
        url = f"{HF_MODELS_ENDPOINT}?{urlencode(params)}"
        
        logger.info(f"请求HuggingFace API: {url}")
        
        logger.info(f"访问HuggingFace API: {url}")
        try:
            response = self.session.get(url, timeout=self.config.get('timeout', 30))
            logger.info(f"HuggingFace API 响应状态: {response.status_code}")
            response.raise_for_status()
            
            models_data = response.json()
            logger.info(f"HuggingFace API 从 {url} 获取 {len(models_data)} 个模型")
            return self._parse_models(models_data)
            
        except requests.RequestException as e:
            logger.error(f"HuggingFace API 访问 {url} 失败: {e}")
            return []
    
    def _build_query_params(self) -> Dict[str, Any]:
        """构建API查询参数
        
        HuggingFace API参数说明:
        - filter: 单个管道类型
        - search: 关键词搜索
        - 使用更智能的过滤策略
        """
        params = {
            'limit': self.config.get('max_items', 30),
            'sort': self.config.get('sort_by', 'lastModified'),
            'direction': self.config.get('direction', -1),
            'full': 'true'  # 获取完整信息
        }
        
        # 使用搜索关键词代替复杂的filter
        search = self.config.get('search', 'ai')
        if search:
            params['search'] = search
        
        # 添加最小下载量过滤
        min_downloads = self.config.get('min_downloads', 0)
        if min_downloads > 0:
            params['downloads'] = f'gte:{min_downloads}'
        
        # 可选：使用单个主要模型类型
        model_types = self.config.get('model_types', [])
        if model_types and len(model_types) == 1:
            params['filter'] = model_types[0]
        
        return params
    
    def _parse_models(self, models_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """解析模型数据"""
        items = []
        
        for model in models_data:
            try:
                item = self._parse_single_model(model)
                if item:
                    items.append(item)
            except Exception as e:
                logger.warning(f"解析模型失败: {e}")
                continue
        
        logger.info(f"解析完成: {len(items)} 个有效模型")
        return items
    
    def _parse_single_model(self, model: Dict[str, Any]) -> Dict[str, Any]:
        """解析单个模型"""
        model_id = model.get('id', '')
        if not model_id:
            return None
        
        # 基本信息
        title = model_id.split('/')[-1]  # 获取模型名称
        author = model_id.split('/')[0] if '/' in model_id else 'unknown'
        
        # 描述信息
        description = model.get('cardData', {}).get('description', '')
        if not description:
            description = model.get('config', {}).get('model_type', 'No description available')
        
        # 标签和关键词
        tags = model.get('tags', [])
        pipeline_tag = model.get('pipeline_tag', '')
        pipeline_tags = [pipeline_tag] if pipeline_tag else []
        all_tags = list(set(tags + pipeline_tags))
        
        # 统计信息
        downloads = model.get('downloads', 0)
        likes = model.get('likes', 0)
        
        # 创建时间
        created_at = model.get('createdAt', '')
        last_modified = model.get('lastModified', '')
        
        # 模型大小信息
        model_size = model.get('siblings', [])
        total_size = sum(s.get('size', 0) for s in model_size)
        
        return {
            'title': title,
            'description': description,
            'url': f'https://huggingface.co/{model_id}',
            'source': 'huggingface_models',
            'content_type': 'model',
            'published_at': created_at or datetime.now().isoformat(),
            'metadata': {
                'model_id': model_id,
                'downloads': downloads,
                'likes': likes,
                'author': author,
                'tags': all_tags,
                'last_modified': last_modified,
                'size_bytes': total_size,
                'language': 'python'  # 大多数HuggingFace模型使用Python
            }
        }
    
    def get_info(self) -> Dict[str, Any]:
        """获取插件信息"""
        return {
            'name': 'huggingface_models',
            'version': '1.1.0',
            'description': 'HuggingFace Models 数据源插件，修复了filter参数问题，支持智能搜索',
            'author': 'AI Radar Team',
            'config_schema': {
                'enabled': {'type': 'bool', 'default': True},
                'max_items': {'type': 'int', 'default': 30},
                'timeout': {'type': 'int', 'default': 30},
                'model_types': {
                    'type': 'list', 
                    'default': ['text-generation', 'image-classification', 'text-classification']
                },
                'min_downloads': {'type': 'int', 'default': 100},
                'sort_by': {
                    'type': 'str', 
                    'default': 'lastModified', 
                    'choices': ['lastModified', 'downloads', 'likes']
                },
                'search': {'type': 'str', 'default': 'ai'},
                'enable_ai_filter': {'type': 'bool', 'default': True}
            }
        }