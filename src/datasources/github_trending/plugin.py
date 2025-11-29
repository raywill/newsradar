"""
GitHub Trending 数据源插件
完全独立的插件实现，不依赖外部配置
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from datetime import datetime
import re
import logging

from ..base import BaseDataSource
from .config import DEFAULT_CONFIG, GITHUB_TRENDING_URLS
from ...filters.filter_manager import FilterManager
from ...filters.ai_filter import AIContentFilter

logger = logging.getLogger(__name__)

class GitHubTrendingPlugin(BaseDataSource):
    """GitHub Trending 数据源插件
    
    这是一个完全独立的插件，包含所有必要的配置和逻辑。
    安装方法：
    1. 将此目录复制到 src/datasources/github_trending/
    2. 在主程序中注册此插件
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        # 使用插件内部配置，支持外部覆盖
        self.config = {**DEFAULT_CONFIG, **(config or {})}
        super().__init__("github_trending", self.config)
        
        # 初始化HTTP会话
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.config.get('user_agent', 'AI-Radar-Bot/1.0')
        })
        
        # 初始化过滤器
        self.filter_manager = FilterManager()
        if self.config.get('enable_ai_filter', True):
            ai_filter = AIContentFilter()
            self.filter_manager.add_filter(ai_filter)
    
    def is_enabled(self) -> bool:
        """检查插件是否启用"""
        return self.config.get('enabled', True)
    
    def fetch(self) -> List[Dict[str, Any]]:
        """获取GitHub Trending数据"""
        all_items = []
        
        # 使用插件内部配置
        languages = self.config.get('languages', ['python'])
        period = self.config.get('period', 'daily')
        max_items = self.config.get('max_items', 50)
        
        for language in languages:
            try:
                items = self._fetch_language_trending(language, period, max_items)
                all_items.extend(items)
                logger.info(f"GitHub Trending [{language}]: 获取 {len(items)} 个项目")
            except Exception as e:
                logger.error(f"GitHub Trending [{language}] 失败: {e}")
        
        # 应用过滤器（入库前过滤）
        if self.filter_manager.filters:
            filtered_items = self.filter_manager.filter_items(all_items)
            logger.info(f"过滤后: {len(all_items)} -> {len(filtered_items)} 个项目")
            return filtered_items[:max_items]
        
        return all_items[:max_items]
    
    def _fetch_language_trending(self, language: str, period: str, max_items: int) -> List[Dict[str, Any]]:
        """获取特定语言的trending项目"""
        urls = GITHUB_TRENDING_URLS.get(period, {})
        url = urls.get(language)
        
        if not url:
            logger.warning(f"未找到 {language} {period} 的URL配置")
            return []
        
        logger.info(f"访问GitHub Trending URL: {url}")
        try:
            response = self.session.get(url, timeout=self.config.get('timeout', 30))
            logger.info(f"GitHub Trending [{language}] 响应状态: {response.status_code}")
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            articles = soup.find_all('article', class_='Box-row')
            
            items = []
            for article in articles[:max_items]:
                try:
                    item = self._parse_article(article, language)
                    if item:
                        items.append(item)
                except Exception as e:
                    logger.warning(f"解析项目失败: {e}")
                    continue
            
            logger.info(f"GitHub Trending [{language}] 从 {url} 获取 {len(items)} 个项目")
            return items
            
        except requests.RequestException as e:
            logger.error(f"GitHub Trending [{language}] 访问 {url} 失败: {e}")
            return []
    
    def _parse_article(self, article, language: str) -> Dict[str, Any]:
        """解析单个项目文章"""
        # 获取仓库链接和名称
        repo_link = article.find('h2', class_='h3')
        if not repo_link:
            repo_link = article.find('h1', class_='h3')
        if not repo_link:
            return None
        
        repo_a = repo_link.find('a')
        if not repo_a:
            return None
        
        repo_path = repo_a.get('href', '').strip('/')
        if not repo_path:
            return None
        
        full_name = repo_path
        owner, repo_name = repo_path.split('/', 1) if '/' in repo_path else ('', repo_path)
        
        # 获取描述
        description_elem = article.find('p', class_='col-9')
        if not description_elem:
            description_elem = article.find('p', class_='')
        description = description_elem.get_text(strip=True) if description_elem else ''
        
        # 获取stars和forks
        stars = 0
        forks = 0
        
        # 查找stars
        stars_elem = article.find('a', href=lambda x: x and '/stargazers' in str(x))
        if stars_elem:
            stars_text = stars_elem.get_text(strip=True)
            stars = self._parse_number(stars_text)
        
        # 查找forks
        forks_elem = article.find('a', href=lambda x: x and '/forks' in str(x))
        if forks_elem:
            forks_text = forks_elem.get_text(strip=True)
            forks = self._parse_number(forks_text)
        
        # 获取语言
        language_elem = article.find('span', itemprop='programmingLanguage')
        detected_language = language_elem.get_text(strip=True) if language_elem else language
        
        # 获取topics作为标签
        topics = []
        topic_links = article.find_all('a', class_='topic-tag')
        for topic_link in topic_links:
            topic = topic_link.get_text(strip=True)
            if topic:
                topics.append(topic)
        
        # 注意：AI检测现在由过滤器处理，这里不再单独判断
        is_ai_related = True  # 默认设为True，实际过滤由FilterManager处理
        
        return {
            'title': repo_name,
            'description': description,
            'url': f'https://github.com/{full_name}',
            'source': 'github_trending',
            'content_type': 'repository',
            'published_at': datetime.now().isoformat(),
            'metadata': {
                'language': detected_language.lower() if detected_language else language,
                'stars': stars,
                'forks': forks,
                'author': owner,
                'tags': topics,
                'full_name': full_name
            }
        }
    
    def _parse_number(self, text: str) -> int:
        """解析数字（处理k、m等单位）"""
        if not text:
            return 0
        
        text = text.strip().lower()
        multipliers = {'k': 1000, 'm': 1000000}
        
        for suffix, multiplier in multipliers.items():
            if text.endswith(suffix):
                try:
                    number = float(text[:-1])
                    return int(number * multiplier)
                except ValueError:
                    return 0
        
        try:
            return int(text.replace(',', ''))
        except ValueError:
            return 0
    
    # _is_ai_related 方法已移除，AI检测由过滤器统一处理
    
    def get_info(self) -> Dict[str, Any]:
        """获取插件信息"""
        return {
            'name': 'github_trending',
            'version': '1.1.0',
            'description': 'GitHub Trending 数据源插件，支持AI内容过滤',
            'author': 'AI Radar Team',
            'config_schema': {
                'enabled': {'type': 'bool', 'default': True},
                'period': {'type': 'str', 'default': 'daily', 'choices': ['daily', 'weekly']},
                'languages': {'type': 'list', 'default': ['python', 'javascript', 'rust', 'typescript']},
                'max_items': {'type': 'int', 'default': 50},
                'timeout': {'type': 'int', 'default': 30},
                'enable_ai_filter': {'type': 'bool', 'default': True}
            }
        }