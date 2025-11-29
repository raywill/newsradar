from abc import ABC, abstractmethod
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class BaseDataSource(ABC):
    """数据源基类，所有数据源必须继承此类"""
    
    def __init__(self, name: str, config: Dict[str, Any] = None):
        self.name = name
        self.config = config or {}
        self.logger = logging.getLogger(f"{__name__}.{name}")
    
    @abstractmethod
    def fetch(self) -> List[Dict[str, Any]]:
        """
        获取数据的主要方法
        
        Returns:
            List[Dict[str, Any]]: 返回标准化的数据列表
            每个数据项应包含以下字段：
            - title: 标题
            - description: 描述
            - url: 链接
            - source: 数据源名称
            - content_type: 内容类型
            - language: 编程语言（如适用）
            - stars: star数量（如适用）
            - forks: fork数量（如适用）
            - author: 作者
            - tags: 标签列表
            - published_at: 发布时间
            - is_ai_related: 是否AI相关
        """
        pass
    
    @abstractmethod
    def is_enabled(self) -> bool:
        """检查数据源是否启用"""
        pass
    
    def validate_item(self, item: Dict[str, Any]) -> bool:
        """验证数据项格式"""
        required_fields = ['title', 'url', 'source']
        for field in required_fields:
            if field not in item or not item[field]:
                self.logger.warning(f"缺少必需字段: {field}")
                return False
        return True
    
    def normalize_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """标准化数据项格式"""
        normalized = {
            'title': str(item.get('title', '')).strip(),
            'description': str(item.get('description', '')).strip(),
            'url': str(item.get('url', '')).strip(),
            'source': str(item.get('source', self.name)).strip(),
            'content_type': str(item.get('content_type', 'repository')).strip(),
            'language': str(item.get('language', '')).strip(),
            'stars': int(item.get('stars', 0)),
            'forks': int(item.get('forks', 0)),
            'author': str(item.get('author', '')).strip(),
            'tags': list(item.get('tags', [])),
            'published_at': item.get('published_at'),
            'is_ai_related': bool(item.get('is_ai_related', True))
        }
        return normalized
    
    def fetch_and_normalize(self) -> List[Dict[str, Any]]:
        """获取并标准化数据"""
        if not self.is_enabled():
            self.logger.info(f"数据源 {self.name} 未启用")
            return []
        
        try:
            raw_items = self.fetch()
            normalized_items = []
            
            for item in raw_items:
                if self.validate_item(item):
                    normalized = self.normalize_item(item)
                    normalized_items.append(normalized)
                else:
                    self.logger.warning(f"跳过无效数据项: {item}")
            
            self.logger.info(f"从 {self.name} 获取了 {len(normalized_items)} 条有效数据")
            return normalized_items
            
        except Exception as e:
            self.logger.error(f"获取数据失败: {e}")
            return []