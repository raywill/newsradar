"""
Hugging Face 官方博客数据源插件
基于 https://huggingface.co/blog/zh 页面结构
"""

from bs4 import BeautifulSoup
from typing import List, Dict, Any
import logging
import re
from datetime import datetime

from ..base_blog import BaseBlogPlugin

logger = logging.getLogger(__name__)


class HuggingFaceBlogPlugin(BaseBlogPlugin):
    """Hugging Face 官方博客插件"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            company_name="HuggingFace",
            blog_url="https://huggingface.co/blog/zh",
            config=config
        )
    
    def _parse_articles(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """解析 Hugging Face 中文博客文章"""
        articles = []
        
        # 基于 Hugging Face 博客页面结构的选择器
        # 文章卡片通常包含在 article 或 div 容器中
        article_containers = soup.select('article, .blog-card, .post-card, .article-card')
        
        # 如果没有找到特定类名，尝试更通用的选择器
        if not article_containers:
            article_containers = soup.select('div[class*="blog"], div[class*="post"], div[class*="article"]')
        
        # 再尝试基于链接结构的选择器
        if not article_containers:
            article_containers = soup.select('a[href*="/blog/"]')
        
        logger.info(f"Hugging Face 找到 {len(article_containers)} 个文章容器")
        
        for container in article_containers[:self.config.get('max_items', 20)]:
            try:
                # 提取标题
                title_elem = container.select_one('h1, h2, h3, .title, .headline, .blog-title')
                if not title_elem:
                    # 尝试从链接文本中提取标题
                    title_elem = container.find('a')
                
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                if not title or len(title) < 5:  # 过滤掉过短的标题
                    continue
                
                # 提取链接
                link_elem = container.select_one('a[href*="/blog/"]')
                if not link_elem:
                    link_elem = container.find('a')
                
                if not link_elem:
                    continue
                
                url = link_elem.get('href', '')
                if url and not url.startswith('http'):
                    if url.startswith('/'):
                        url = f"https://huggingface.co{url}"
                    else:
                        url = f"https://huggingface.co/{url}"
                
                # 提取描述
                desc_elem = container.select_one('.description, .summary, .excerpt, p')
                description = desc_elem.get_text(strip=True)[:300] if desc_elem else ""
                
                # 提取作者信息
                author_elem = container.select_one('.author, .byline, .author-name')
                author = author_elem.get_text(strip=True) if author_elem else "Hugging Face"
                
                # 提取日期
                date_elem = container.select_one('time, .date, .publish-date')
                published_at = None
                if date_elem:
                    published_at = date_elem.get('datetime') or date_elem.get_text(strip=True)
                
                # 提取标签
                tag_elems = container.select('.tag, .category, .topic')
                tags = [tag.get_text(strip=True) for tag in tag_elems]
                
                # 基于标题和描述添加智能标签
                if not tags:
                    tags = self._extract_tags_from_content(title, description)
                
                article = self._standardize_article(
                    title=title,
                    description=description,
                    url=url,
                    author=author,
                    published_at=published_at,
                    tags=tags
                )
                articles.append(article)
                
            except Exception as e:
                logger.warning(f"解析 Hugging Face 文章失败: {e}")
                continue
        
        # 如果上述方法没有找到文章，尝试更激进的解析策略
        if not articles:
            articles = self._parse_with_fallback_strategy(soup)
        
        logger.info(f"Hugging Face 解析完成: 从 {len(article_containers)} 个容器中提取 {len(articles)} 篇文章")
        return articles
    
    def _extract_tags_from_content(self, title: str, description: str) -> List[str]:
        """从标题和描述中提取标签"""
        tags = ['huggingface', 'blog', 'ai']
        
        # 关键词映射
        keyword_tags = {
            'robot': 'robotics',
            'robotics': 'robotics',
            'leRobot': 'robotics',
            'transformer': 'transformers',
            'diffusion': 'diffusion-models',
            'llm': 'large-language-models',
            'language model': 'large-language-models',
            'dataset': 'datasets',
            'training': 'training',
            'fine-tune': 'fine-tuning',
            'inference': 'inference',
            'api': 'api',
            'hub': 'hub',
            'space': 'spaces',
            'model': 'models',
            'pipeline': 'pipelines',
            'token': 'tokenization',
            'embedding': 'embeddings',
            'multimodal': 'multimodal',
            'vision': 'computer-vision',
            'audio': 'audio',
            'nlp': 'natural-language-processing'
        }
        
        content = f"{title} {description}".lower()
        for keyword, tag in keyword_tags.items():
            if keyword.lower() in content:
                tags.append(tag)
        
        return list(set(tags))  # 去重
    
    def _parse_with_fallback_strategy(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """备用解析策略，当主要解析失败时使用"""
        articles = []
        
        # 尝试查找所有包含博客链接的元素
        blog_links = soup.find_all('a', href=re.compile(r'/blog/\w+'))
        
        for link in blog_links[:self.config.get('max_items', 20)]:
            try:
                title = link.get_text(strip=True)
                if not title or len(title) < 5:
                    continue
                
                url = link.get('href', '')
                if url and not url.startswith('http'):
                    url = f"https://huggingface.co{url}"
                
                # 查找最近的描述文本
                parent = link.find_parent(['div', 'article', 'section'])
                description = ""
                if parent:
                    desc_elem = parent.find(['p', 'div'], string=True)
                    if desc_elem:
                        description = desc_elem.get_text(strip=True)[:300]
                
                article = self._standardize_article(
                    title=title,
                    description=description,
                    url=url,
                    tags=['huggingface', 'blog', 'ai']
                )
                articles.append(article)
                
            except Exception as e:
                logger.warning(f"备用解析策略失败: {e}")
                continue
        
        return articles