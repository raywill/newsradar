"""
插件渲染接口
支持插件自主渲染内容
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
import json


class BaseRenderer(ABC):
    """渲染器基类
    
    所有插件必须实现此接口以支持自主渲染
    """
    
    @abstractmethod
    def render_item(self, item: Dict[str, Any]) -> str:
        """
        渲染单个项目
        
        Args:
            item: 包含title, description, url, source, metadata的项目数据
            
        Returns:
            str: HTML字符串
        """
        pass
    
    @abstractmethod
    def render_list(self, items: List[Dict[str, Any]]) -> str:
        """
        渲染项目列表
        
        Args:
            items: 项目列表
            
        Returns:
            str: HTML字符串
        """
        pass


class DefaultRenderer(BaseRenderer):
    """默认渲染器"""
    
    def render_item(self, item: Dict[str, Any]) -> str:
        """默认项目渲染"""
        metadata = item.get('metadata', {})
        
        html = f"""
        <div class="item" data-source="{item['source']}">
            <h3><a href="{item['url']}" target="_blank">{item['title']}</a></h3>
            <p>{item['description']}</p>
            <div class="meta">
                来源: {item['source']}
                {self._render_metadata(metadata)}
            </div>
        </div>
        """
        return html
    
    def render_list(self, items: List[Dict[str, Any]]) -> str:
        """默认列表渲染"""
        if not items:
            return "<p>暂无数据</p>"
        
        html_parts = []
        for item in items:
            html_parts.append(self.render_item(item))
        
        return "".join(html_parts)
    
    def _render_metadata(self, metadata: Dict[str, Any]) -> str:
        """渲染metadata"""
        if not metadata:
            return ""
        
        parts = []
        for key, value in metadata.items():
            if isinstance(value, (int, float)):
                parts.append(f"{key}: {value}")
            elif isinstance(value, str):
                parts.append(f"{key}: {value}")
        
        if parts:
            return f"<br><small>{', '.join(parts)}</small>"
        return ""