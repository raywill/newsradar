"""
博客插件基类
为所有博客插件提供通用功能
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from datetime import datetime
import logging
from abc import ABC, abstractmethod

from ..base import BaseDataSource
from ..renderer import BaseRenderer, DefaultRenderer
from ...filters.filter_manager import FilterManager
from ...filters.ai_filter import AIContentFilter

logger = logging.getLogger(__name__)


class BaseBlogPlugin(BaseDataSource, ABC):
    """博客插件基类
    
    所有博客插件都继承此类，只需实现特定博客的解析逻辑
    """
    
    def __init__(self, company_name: str, blog_url: str, config: Dict[str, Any] = None):
        self.company_name = company_name
        self.blog_url = blog_url
        
        # 默认配置
        default_config = {
            'enabled': True,
            'max_items': 20,
            'timeout': 30,
            'user_agent': f'{company_name}-Blog-Bot/1.0',
            'enable_ai_filter': True,
            'keywords': ['AI', 'machine learning', 'model', 'research', 'announcement']
        }
        
        self.config = {**default_config, **(config or {})}
        super().__init__(f"{company_name.lower()}_blog", self.config)
        
        # 初始化HTTP会话
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.config.get('user_agent', f'{company_name}-Blog-Bot/1.0'),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        
        # 禁用系统代理以避免SOCKS代理问题
        self.session.trust_env = False
        
        # 初始化过滤器和渲染器
        self.filter_manager = FilterManager()
        if self.config.get('enable_ai_filter', True):
            keywords = self.config.get('keywords', [])
            ai_filter = AIContentFilter(keywords=keywords)
            self.filter_manager.add_filter(ai_filter)
        
        self.renderer = self._create_renderer()
    
    def _create_renderer(self) -> BaseRenderer:
        """创建渲染器"""
        return DefaultRenderer()
    
    def render_item(self, item: Dict[str, Any]) -> str:
        """渲染单个博客文章"""
        return self.renderer.render_item(item)
    
    def render_list(self, items: List[Dict[str, Any]]) -> str:
        """渲染博客文章列表"""
        return self.renderer.render_list(items)
    
    def is_enabled(self) -> bool:
        """检查插件是否启用"""
        return self.config.get('enabled', True)
    
    def fetch(self) -> List[Dict[str, Any]]:
        """获取博客文章"""
        try:
            articles = self._fetch_blog_articles()
            
            # 应用过滤器（入库前过滤）
            if self.filter_manager.filters:
                filtered_articles = self.filter_manager.filter_items(articles)
                logger.info(f"{self.company_name}博客过滤后: {len(articles)} -> {len(filtered_articles)} 篇文章")
                return filtered_articles
            
            return articles
            
        except Exception as e:
            logger.error(f"获取{self.company_name}博客失败: {e}")
            return []
    
    def _fetch_blog_articles(self) -> List[Dict[str, Any]]:
        """获取博客文章列表 - 子类实现"""
        logger.info(f"访问{self.company_name}博客: {self.blog_url}")
        
        # 配置重试策略
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        try:
            # 增加超时时间并添加连接池参数
            timeout = self.config.get('timeout', 30)
            response = self.session.get(
                self.blog_url, 
                timeout=timeout,
                allow_redirects=True,
                stream=False
            )
            logger.info(f"{self.company_name}博客 响应状态: {response.status_code}")
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            articles = self._parse_articles(soup)
            logger.info(f"{self.company_name}博客 从 {self.blog_url} 获取 {len(articles)} 篇文章")
            return articles
            
        except requests.RequestException as e:
            logger.error(f"{self.company_name}博客 访问 {self.blog_url} 失败: {e}")
            
            # 提供网络诊断信息
            import socket
            try:
                host = self.blog_url.split('/')[2]
                ip = socket.gethostbyname(host)
                logger.info(f"DNS解析 {host} -> {ip}")
            except Exception as dns_e:
                logger.warning(f"DNS解析失败: {dns_e}")
            
            return []
    
    @abstractmethod
    def _parse_articles(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """解析博客文章 - 每个博客实现"""
        pass
    
    def _standardize_article(self, title: str, description: str, url: str, 
                           author: str = None, published_at: str = None, 
                           tags: List[str] = None) -> Dict[str, Any]:
        """标准化文章格式（新架构）"""
        return {
            'title': title,
            'description': description,
            'url': url,
            'source': f"{self.company_name.lower()}_blog",
            'content_type': 'blog_post',
            'published_at': published_at or datetime.now().isoformat(),
            'metadata': {
                'author': author or self.company_name,
                'tags': tags or [self.company_name.lower(), 'blog', 'ai'],
                'company': self.company_name,
                'blog_url': self.blog_url
            }
        }
    
    def get_info(self) -> Dict[str, Any]:
        """获取插件信息"""
        return {
            'name': f"{self.company_name.lower()}_blog",
            'version': '1.0.0',
            'description': f'{self.company_name}官方博客数据源插件',
            'author': 'AI Radar Team',
            'config_schema': {
                'enabled': {'type': 'bool', 'default': True},
                'max_items': {'type': 'int', 'default': 20},
                'timeout': {'type': 'int', 'default': 30},
                'keywords': {'type': 'list', 'default': ['AI', 'machine learning', 'model', 'research']},
                'enable_ai_filter': {'type': 'bool', 'default': True}
            }
        }