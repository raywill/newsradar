"""
插件管理器
负责发现和注册所有数据源插件
使用简单的类注册机制
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Any, Type
import logging

from .base import BaseDataSource

logger = logging.getLogger(__name__)

class PluginManager:
    """插件管理器 - 简单的插件注册系统"""
    
    def __init__(self, plugins_dir: str = None):
        self.plugins_dir = Path(plugins_dir or Path(__file__).parent)
        self.plugins: Dict[str, Type[BaseDataSource]] = {}
        self.register_builtin_plugins()
    
    def register_builtin_plugins(self):
        """注册内置插件"""
        # 注册数据源插件
        plugins_to_register = [
            ('github_trending', '.github_trending.plugin', 'GitHubTrendingPlugin'),
            ('huggingface_models', '.huggingface_models.plugin', 'HuggingFaceModelsPlugin'),
        # 注册博客插件
        ('anthropic_blog', '.blogs.anthropic_blog.plugin', 'AnthropicBlogPlugin'),
        ('techcrunch_ai', '.blogs.techcrunch_ai.plugin', 'TechCrunchAIPlugin'),
        ('huggingface_blog', '.blogs.huggingface_blog.plugin', 'HuggingFaceBlogPlugin'),
        ('hackernews', '.blogs.hackernews.plugin', 'HackerNewsPlugin'),
        ]
        
        for plugin_name, module_path, class_name in plugins_to_register:
            try:
                # 动态导入插件
                module = __import__(f'src.datasources{module_path}', fromlist=[class_name])
                plugin_class = getattr(module, class_name)
                self.plugins[plugin_name] = plugin_class
                logger.info(f"✅ 已注册内置插件: {plugin_name}")
            except ImportError as e:
                logger.warning(f"❌ 无法注册{plugin_name}插件: {e}")
    
    def register_plugin(self, name: str, plugin_class: Type[BaseDataSource]):
        """手动注册插件"""
        if issubclass(plugin_class, BaseDataSource):
            self.plugins[name] = plugin_class
            logger.info(f"✅ 已注册插件: {name}")
        else:
            logger.error(f"❌ 插件 {name} 必须继承 BaseDataSource")
    
    def get_plugin(self, name: str) -> Type[BaseDataSource]:
        """获取插件类"""
        return self.plugins.get(name)
    
    def get_all_plugins(self) -> Dict[str, Type[BaseDataSource]]:
        """获取所有插件"""
        return self.plugins.copy()
    
    def get_enabled_plugins(self, global_config: Dict[str, Any] = None) -> List[BaseDataSource]:
        """获取启用的插件实例"""
        enabled_plugins = []
        global_config = global_config or {}
        
        for plugin_name, plugin_class in self.plugins.items():
            # 获取插件特定配置
            plugin_config = global_config.get(plugin_name, {})
            
            try:
                plugin_instance = plugin_class(plugin_config)
                if plugin_instance.is_enabled():
                    enabled_plugins.append(plugin_instance)
                    logger.info(f"✅ 启用插件: {plugin_name}")
                else:
                    logger.info(f"⏭️  跳过禁用插件: {plugin_name}")
            except Exception as e:
                logger.error(f"创建插件实例 {plugin_name} 失败: {e}")
        
        return enabled_plugins
    
    def list_plugins(self) -> List[Dict[str, Any]]:
        """列出所有可用插件"""
        plugins_info = []
        for name, plugin_class in self.plugins.items():
            try:
                info = plugin_class().get_info()
                plugins_info.append({
                    'name': name,
                    'version': info.get('version', '1.0.0'),
                    'description': info.get('description', f'{name} 数据源插件'),
                    'enabled': True
                })
            except Exception:
                plugins_info.append({
                    'name': name,
                    'version': '1.0.0',
                    'description': f'{name} 数据源插件',
                    'enabled': True
                })
        return plugins_info