#!/usr/bin/env python3
"""
TechCrunch AI分类调试脚本
分析实际HTML结构并修复选择器
"""

import sys
import requests
from bs4 import BeautifulSoup
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def debug_techcrunch():
    """调试TechCrunch AI分类"""
    url = "https://techcrunch.com/category/artificial-intelligence/"
    
    print(f"=== 调试TechCrunch: {url} ===")
    
    try:
        # 获取页面内容
        response = requests.get(url, timeout=30, headers={
            'User-Agent': 'AI-Radar-Bot/1.0'
        })
        print(f"响应状态: {response.status_code}")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 分析页面结构
        print("\n=== 页面结构分析 ===")
        
        # 查找所有可能的容器
        containers = soup.find_all(['article', 'div', 'li', 'section'])
        print(f"找到 {len(containers)} 个容器")
        
        # 查找标题
        titles = soup.find_all(['h1', 'h2', 'h3', 'h4'])
        print(f"找到 {len(titles)} 个标题")
        
        # 查找链接
        links = soup.find_all('a', href=True)
        print(f"找到 {len(links)} 个链接")
        
        # 查找文章容器
        print("\n=== 文章容器分析 ===")
        
        # 尝试不同的选择器
        selectors = [
            'article.post-block',
            'div.post-item',
            'li.river-block',
            'div.post-block',
            'article',
            'div[data-module="ArticleRiver"]',
            'div[data-module="ArticleList"]',
            'div[data-module="ArticleRiver"] article',
            'div[data-module="ArticleList"] article'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                print(f"✅ 选择器 '{selector}' 找到 {len(elements)} 个元素")
                
                # 显示前3个元素的详细信息
                for i, elem in enumerate(elements[:3]):
                    print(f"  元素 {i+1}:")
                    title_elem = elem.select_one('h2, h3, h4, .post-title, .river-title')
                    if title_elem:
                        print(f"    标题: {title_elem.get_text(strip=True)[:50]}...")
                    
                    link_elem = elem.select_one('a[href]')
                    if link_elem:
                        print(f"    链接: {link_elem.get('href', '')}")
                    
                    desc_elem = elem.select_one('.post-excerpt, .excerpt, p')
                    if desc_elem:
                        print(f"    描述: {desc_elem.get_text(strip=True)[:50]}...")
            else:
                print(f"❌ 选择器 '{selector}' 未找到元素")
        
        # 查找所有可能的标题和链接
        print("\n=== 所有可能的标题和链接 ===")
        
        # 查找所有文章标题
        possible_titles = soup.find_all(['h2', 'h3', 'h4'])
        for i, title in enumerate(possible_titles[:5]):
            print(f"标题 {i+1}: {title.get_text(strip=True)[:80]}...")
        
        # 查找所有可能的链接
        possible_links = soup.find_all('a', href=True)
        for i, link in enumerate(possible_links[:5]):
            href = link.get('href', '')
            if href and '/202' in href:  # 2024年的文章
                print(f"链接 {i+1}: {href}")
        
        # 尝试提取实际文章
        print("\n=== 实际文章提取测试 ===")
        
        # 使用更精确的选择器
        articles = soup.select('article[data-module="ArticleRiver"]')
        if not articles:
            articles = soup.select('div[data-module="ArticleRiver"] article')
        if not articles:
            articles = soup.select('article.post-block')
        if not articles:
            articles = soup.select('div.post-item')
        
        print(f"最终找到 {len(articles)} 个文章")
        
        extracted_articles = []
        for article in articles[:5]:
            try:
                title_elem = article.select_one('h2 a, h3 a, .post-title a')
                if not title_elem:
                    title_elem = article.find('h2') or article.find('h3')
                
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    link = title_elem.get('href', '')
                    if not link.startswith('http'):
                        link = f"https://techcrunch.com{link}"
                    
                    desc_elem = article.select_one('.post-excerpt, .excerpt, p')
                    description = desc_elem.get_text(strip=True)[:200] if desc_elem else ""
                    
                    extracted_articles.append({
                        'title': title,
                        'url': link,
                        'description': description
                    })
            except Exception as e:
                print(f"解析文章失败: {e}")
        
        print(f"\n提取到 {len(extracted_articles)} 篇文章:")
        for i, article in enumerate(extracted_articles):
            print(f"{i+1}. {article['title'][:50]}...")
            print(f"   URL: {article['url']}")
            print(f"   描述: {article['description'][:50]}...")
        
        return extracted_articles
        
    except Exception as e:
        print(f"调试失败: {e}")
        return []

if __name__ == "__main__":
    articles = debug_techcrunch()
    print(f"\n=== 调试完成，找到 {len(articles)} 篇文章 ===")