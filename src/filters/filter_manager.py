"""
过滤器管理器
统一管理多个过滤器，提供链式过滤功能
"""

import logging
from typing import Dict, Any, List, Optional
from .base import BaseFilter, FilterResult

logger = logging.getLogger(__name__)


class FilterManager:
    """过滤器管理器
    
    负责管理多个过滤器，提供统一的过滤接口
    """
    
    def __init__(self):
        self.filters: List[BaseFilter] = []
        self.filter_map: Dict[str, BaseFilter] = {}
    
    def add_filter(self, filter_instance: BaseFilter):
        """添加过滤器"""
        self.filters.append(filter_instance)
        self.filter_map[filter_instance.name] = filter_instance
        logger.info(f"添加过滤器: {filter_instance.name}")
    
    def remove_filter(self, filter_name: str):
        """移除过滤器"""
        if filter_name in self.filter_map:
            filter_instance = self.filter_map[filter_name]
            self.filters.remove(filter_instance)
            del self.filter_map[filter_name]
            logger.info(f"移除过滤器: {filter_name}")
    
    def get_filter(self, filter_name: str) -> Optional[BaseFilter]:
        """获取指定过滤器"""
        return self.filter_map.get(filter_name)
    
    def should_include(self, item: Dict[str, Any]) -> bool:
        """
        判断是否应该包含此项目
        
        所有启用的过滤器都必须通过
        
        Args:
            item: 项目数据
            
        Returns:
            bool: 是否应该包含
        """
        if not self.filters:
            logger.debug("没有配置过滤器，允许所有项目")
            return True
        
        enabled_filters = [f for f in self.filters if f.is_enabled()]
        if not enabled_filters:
            logger.debug("没有启用的过滤器，允许所有项目")
            return True
        
        for filter_instance in enabled_filters:
            try:
                result = filter_instance.should_include(item)
                if not result.should_include:
                    logger.debug(
                        f"项目 '{item.get('title', 'Unknown')}' "
                        f"被过滤器 '{filter_instance.name}' 拒绝: {result.reason}"
                    )
                    return False
            except Exception as e:
                logger.error(
                    f"过滤器 '{filter_instance.name}' 处理项目时出错: {e}"
                )
                # 出错时默认允许通过，避免阻塞数据流
                continue
        
        logger.debug(
            f"项目 '{item.get('title', 'Unknown')}' "
            f"通过所有 {len(enabled_filters)} 个过滤器"
        )
        return True
    
    def filter_items(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        过滤项目列表
        
        Args:
            items: 原始项目列表
            
        Returns:
            List[Dict[str, Any]]: 过滤后的项目列表
        """
        if not items:
            return []
        
        filtered_items = []
        for item in items:
            if self.should_include(item):
                filtered_items.append(item)
        
        logger.info(
            f"过滤完成: {len(items)} -> {len(filtered_items)} "
            f"({len(items) - len(filtered_items)} 个被过滤)"
        )
        return filtered_items
    
    def list_filters(self) -> List[Dict[str, Any]]:
        """列出所有过滤器状态"""
        return [
            {
                'name': f.name,
                'enabled': f.is_enabled(),
                'type': f.__class__.__name__
            }
            for f in self.filters
        ]