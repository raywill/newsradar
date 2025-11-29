#!/usr/bin/env python3
"""
TechCrunch详细调试
"""

import sys
import requests
from bs4 import BeautifulSoup
import logging

logging.basicConfig(level=logging.INFO)

def test_techcrunch_detailed():
    url = "https://techcrunch.com/category/artificial-intelligence/"
    
    print(f"=== 详细调试: {url} ===")
    
    try:
        response = requests.get(url, timeout=30, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        print(f"状态码: {response.status_code}")
        print(f"内容长度: {len(response.text)} 字符")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 打印页面结构
        print("\n=== 页面结构 ===")
        
        # 查找所有article标签
        all_articles = soup.find_all('article')
        print(f"找到 {len(all_articles)} 个article标签")
        
        # 查找所有h标签
        all_h = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        print(f"找到 {len(all_h)} 个标题标签")
        
        # 查找所有a标签
        all_links = soup.find_all('a', href=True)
        print(f"找到 {len(all_links)} 个链接")
        
        # 打印前几个article的详细信息
        for i, article in enumerate(all_articles[:3]):
            print(f"\n--- Article {i+1} ---")
            print(f"标签: {article.name}")
            print(f"类: {article.get('class', [])}")
            print(f"数据属性: {article.attrs}")
            
            # 查找标题
            title = article.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            if title:
                print(f"标题: {title.get_text(strip=True)[:50]}...")
            
            # 查找链接
            link = article.find('a', href=True)
            if link:
                print(f"链接: {link.get('href', '')}")
        
        # 尝试更简单的选择器
        print("\n=== 简单选择器测试 ===")
        
        # 查找所有h2标签
        h2_tags = soup.find_all('h2')
        print(f"找到 {len(h2_tags)} 个h2标签")
        
        # 查找所有a标签
        a_tags = soup.find_all('a', href=True)
        print(f"找到 {len(a_tags)} 个a标签")
        
        # 查找包含特定文本的元素
        ai_articles = []
        for h in soup.find_all(['h2', 'h3', 'h4']):
            text = h.get_text(strip=True)
            if 'AI' in text.upper() or 'artificial' in text.lower():
                link = h.find('a') or h.find_parent('a')
                if link:
                    href = link.get('href', '')
                    if href:
                        ai_articles.append({
                            'title': text,
                            'url': href
                        })
        
        print(f"\n找到 {len(ai_articles)} 个AI相关文章")
        for article in ai_articles[:3]:
            print(f"- {article['title'][:50]}...")
            print(f"  {article['url']}")
        
        return ai_articles
        
    except Exception as e:
        print(f"错误: {e}")
        return []

if __name__ == "__main__":
    articles = test_techcrunch_detailed()
    print(f"\n=== 找到 {len(articles)} 篇文章 ===")