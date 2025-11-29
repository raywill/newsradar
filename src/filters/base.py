"""
过滤器基类
定义统一的过滤接口，框架层只依赖此接口
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, NamedTuple


class FilterResult(NamedTuple):
    """过滤结果"""
    should_include: bool  # 是否应该包含此项目
    reason: str = ""      # 过滤原因（用于日志和调试）
    metadata: Dict[str, Any] = None  # 额外的元数据


class BaseFilter(ABC):
    """过滤器基类
    
    所有过滤器必须实现此接口，框架层只依赖此抽象，
    不依赖具体的过滤实现细节。
    """
    
    def __init__(self, name: str, enabled: bool = True):
        self.name = name
        self.enabled = enabled
    
    @abstractmethod
    def should_include(self, item: Dict[str, Any]) -> FilterResult:
        """
        判断是否应该包含此项目
        
        Args:
            item: 项目数据字典，包含标准化字段
            
        Returns:
            FilterResult: 过滤结果
        """
        pass
    
    def enable(self):
        """启用过滤器"""
        self.enabled = True
    
    def disable(self):
        """禁用过滤器"""
        self.enabled = False
    
    def is_enabled(self) -> bool:
        """检查过滤器是否启用"""
        return self.enabled