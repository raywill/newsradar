"""
Anthropic官方博客数据源插件
"""

from bs4 import BeautifulSoup
from typing import List, Dict, Any

from ..base_blog import BaseBlogPlugin


class AnthropicBlogPlugin(BaseBlogPlugin):
    """Anthropic官方博客插件"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            company_name="Anthropic",
            blog_url="https://www.anthropic.com/news",
            config=config
        )
    
    def _parse_articles(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """解析Anthropic博客文章"""
        articles = []
        
        # Anthropic新闻/研究页面选择器
        article_elements = soup.select('.news-item, .research-item, .post-item, article')
        
        for element in article_elements[:self.config.get('max_items', 20)]:
            try:
                # 提取标题
                title_elem = element.select_one('h1, h2, h3, .title, .headline')
                title = title_elem.get_text(strip=True) if title_elem else "Untitled"
                
                # 提取描述
                desc_elem = element.select_one('.summary, .description, .excerpt, p')
                description = desc_elem.get_text(strip=True)[:200] if desc_elem else ""
                
                # 提取链接
                link_elem = element.select_one('a[href]') or title_elem.find_parent('a')
                if link_elem:
                    url = link_elem.get('href', '')
                    if url and not url.startswith('http'):
                        url = f"https://www.anthropic.com{url}"
                else:
                    continue
                
                # 提取日期
                date_elem = element.select_one('time, .date, .publish-date')
                published_at = date_elem.get('datetime') if date_elem else None
                
                article = self._standardize_article(
                    title=title,
                    description=description,
                    url=url,
                    published_at=published_at,
                    tags=['anthropic', 'ai-safety', 'research', 'blog']
                )
                articles.append(article)
                
            except Exception as e:
                continue
        
        return articles