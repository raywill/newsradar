"""
TechCrunch AI分类博客数据源插件
修复后的版本，基于实际HTML结构
"""

from bs4 import BeautifulSoup
from typing import List, Dict, Any
import logging

from ..base_blog import BaseBlogPlugin

logger = logging.getLogger(__name__)


class TechCrunchAIPlugin(BaseBlogPlugin):
    """TechCrunch AI分类博客插件"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            company_name="TechCrunch",
            blog_url="https://techcrunch.com/category/artificial-intelligence/",
            config=config
        )
    
    def _parse_articles(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """解析TechCrunch AI分类文章 - 修复版本"""
        articles = []
        
        # 基于实际HTML结构的选择器
        # 使用更灵活的选择器来匹配TechCrunch的现代结构
        
        # 主要文章容器
        article_containers = soup.select('article[data-module="ArticleRiver"]')
        if not article_containers:
            article_containers = soup.select('article')
        if not article_containers:
            article_containers = soup.select('div[data-module="ArticleRiver"] article')
        
        logger.info(f"TechCrunch 找到 {len(article_containers)} 个文章容器")
        
        for container in article_containers[:self.config.get('max_items', 20)]:
            try:
                # 提取标题
                title_elem = container.select_one('h2 a, h3 a, h4 a')
                if not title_elem:
                    title_elem = container.find('h2') or container.find('h3')
                
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                
                # 提取链接
                link_elem = title_elem if title_elem.name == 'a' else title_elem.find('a')
                if not link_elem:
                    link_elem = container.select_one('a[href]')
                
                if not link_elem:
                    continue
                
                url = link_elem.get('href', '')
                if url and not url.startswith('http'):
                    url = f"https://techcrunch.com{url}"
                
                # 提取描述
                desc_elem = container.select_one('.post-excerpt, .excerpt, p')
                description = desc_elem.get_text(strip=True)[:300] if desc_elem else ""
                
                # 提取作者
                author_elem = container.select_one('.author, .byline')
                author = author_elem.get_text(strip=True) if author_elem else "TechCrunch"
                
                # 提取日期
                date_elem = container.select_one('time')
                published_at = date_elem.get('datetime') if date_elem else None
                
                # 提取标签
                tag_elems = container.select('.tag, .category')
                tags = [tag.get_text(strip=True) for tag in tag_elems]
                
                article = self._standardize_article(
                    title=title,
                    description=description,
                    url=url,
                    author=author,
                    published_at=published_at,
                    metadata={
                        'tags': tags,
                        'source': 'techcrunch',
                        'category': 'artificial-intelligence',
                        'original_url': url
                    }
                )
                articles.append(article)
                
            except Exception as e:
                logger.warning(f"解析TechCrunch文章失败: {e}")
                continue
        
        logger.info(f"TechCrunch 解析完成: 从 {len(article_containers)} 个容器中提取 {len(articles)} 篇文章")
        return articles