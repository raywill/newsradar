#!/usr/bin/env python3
"""
验证Supabase文章标题的测试
"""

import sys
import requests
from bs4 import BeautifulSoup
import logging

logging.basicConfig(level=logging.INFO)

def test_supabase_titles():
    url = "https://techcrunch.com/category/artificial-intelligence/"
    
    print(f"=== 验证Supabase文章标题: {url} ===")
    
    try:
        response = requests.get(url, timeout=30, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找所有可能的文章标题
        all_titles = []
        
        # 查找各种标题标签
        for tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            elements = soup.find_all(tag)
            for elem in elements:
                text = elem.get_text(strip=True)
                if text and len(text) > 10:  # 过滤掉太短的文本
                    link = elem.find('a') or elem.find_parent('a')
                    url = link.get('href', '') if link else ''
                    all_titles.append({
                        'title': text,
                        'url': url,
                        'tag': tag
                    })
        
        print(f"找到 {len(all_titles)} 个标题")
        
        # 搜索Supabase相关标题
        supabase_titles = []
        expected_title_4 = "Supabase hit $5B by turning down million-dollar contracts. Here’s why...."
        expected_title_5 = "Supabase CEO on the “painful” decisions that built a $5B company..."
        
        for item in all_titles:
            title = item['title']
            if 'supabase' in title.lower():
                supabase_titles.append(item)
                print(f"\n找到Supabase文章:")
                print(f"标题: {title}")
                print(f"URL: {item['url']}")
                print(f"标签: {item['tag']}")
                
                # 检查是否匹配预期标题
                if expected_title_4.lower() in title.lower():
                    print("✅ 匹配预期标题4")
                elif expected_title_5.lower() in title.lower():
                    print("✅ 匹配预期标题5")
                else:
                    print("❌ 不匹配预期标题")
        
        if not supabase_titles:
            print("\n❌ 未找到Supabase相关文章")
            
            # 打印前10个标题供参考
            print("\n前10个标题示例:")
            for i, item in enumerate(all_titles[:10]):
                print(f"{i+1}. {item['title']}")
        
        return supabase_titles
        
    except Exception as e:
        print(f"错误: {e}")
        return []

if __name__ == "__main__":
    articles = test_supabase_titles()