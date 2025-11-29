#!/usr/bin/env python3
"""
AI应用雷达 - 本地测试脚本
无需外部依赖，使用Python内置库
"""

import sys
import os
import sqlite3
import json
import http.server
import socketserver
import threading
import time
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError

# 添加src到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

class SimpleHTTPServer:
    """简单的HTTP服务器"""
    
    def __init__(self, port=8000):
        self.port = port
        self.server = None
        self.thread = None
    
    def start(self):
        """启动服务器"""
        os.chdir("static")
        handler = http.server.SimpleHTTPRequestHandler
        self.server = socketserver.TCPServer(("", self.port), handler)
        
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.daemon = True
        self.thread.start()
        
        print(f"🌐 HTTP服务器启动在 http://localhost:{self.port}")
        return True
    
    def stop(self):
        """停止服务器"""
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            print("🛑 HTTP服务器已停止")

class SimpleCrawler:
    """简化版爬虫"""
    
    def __init__(self):
        self.db_path = Path("data/newsradar.db")
        self.init_database()
    
    def init_database(self):
        """初始化数据库"""
        self.db_path.parent.mkdir(exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                url TEXT,
                source TEXT,
                content_type TEXT DEFAULT 'repository',
                language TEXT,
                stars INTEGER DEFAULT 0,
                forks INTEGER DEFAULT 0,
                author TEXT,
                tags TEXT,
                published_at TIMESTAMP,
                discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_ai_related BOOLEAN DEFAULT 1
            );
        """)
        conn.commit()
        conn.close()
    
    def crawl_mock_data(self):
        """爬取模拟数据（用于测试）"""
        mock_items = [
            {
                'title': 'LangChain',
                'description': 'Building applications with LLMs through composability',
                'url': 'https://github.com/langchain-ai/langchain',
                'source': 'github_trending',
                'content_type': 'repository',
                'language': 'python',
                'stars': 91234,
                'forks': 12345,
                'author': 'langchain-ai',
                'tags': ['llm', 'ai', 'nlp', 'python'],
                'is_ai_related': True
            },
            {
                'title': 'AutoGPT',
                'description': 'An experimental open-source attempt to make GPT-4 fully autonomous',
                'url': 'https://github.com/Significant-Gravitas/AutoGPT',
                'source': 'github_trending',
                'content_type': 'repository',
                'language': 'python',
                'stars': 167890,
                'forks': 45678,
                'author': 'Significant-Gravitas',
                'tags': ['autonomous', 'gpt', 'ai', 'agent'],
                'is_ai_related': True
            },
            {
                'title': 'Stable Diffusion WebUI',
                'description': 'Stable Diffusion web UI',
                'url': 'https://github.com/AUTOMATIC1111/stable-diffusion-webui',
                'source': 'github_trending',
                'content_type': 'repository',
                'language': 'python',
                'stars': 134567,
                'forks': 34567,
                'author': 'AUTOMATIC1111',
                'tags': ['stable-diffusion', 'image-generation', 'ai', 'webui'],
                'is_ai_related': True
            }
        ]
        
        conn = sqlite3.connect(self.db_path)
        for item in mock_items:
            conn.execute("""
                INSERT OR IGNORE INTO items (
                    title, description, url, source, content_type, language,
                    stars, forks, author, tags, published_at, is_ai_related
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item['title'], item['description'], item['url'],
                item['source'], item['content_type'], item['language'],
                item['stars'], item['forks'], item['author'],
                json.dumps(item['tags']), datetime.now().isoformat(),
                item['is_ai_related']
            ))
        conn.commit()
        conn.close()
        
        print(f"✅ 已添加 {len(mock_items)} 条测试数据")
        return len(mock_items)
    
    def get_recent_items(self, limit=50):
        """获取最近的项目"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        
        cursor = conn.execute("""
            SELECT * FROM items 
            ORDER BY discovered_at DESC 
            LIMIT ?
        """, (limit,))
        
        items = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return items

def generate_html(items):
    """生成HTML页面"""
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI应用雷达 - 本地测试</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background: #f5f5f5;
            color: #333;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .item {{
            background: white;
            margin-bottom: 15px;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .item h3 {{
            margin: 0 0 10px 0;
            color: #2c3e50;
        }}
        .item a {{
            color: #3498db;
            text-decoration: none;
        }}
        .item a:hover {{
            text-decoration: underline;
        }}
        .meta {{
            color: #7f8c8d;
            font-size: 0.9em;
            margin: 5px 0;
        }}
        .tag {{
            display: inline-block;
            background: #ecf0f1;
            color: #2c3e50;
            padding: 3px 8px;
            margin: 2px;
            border-radius: 12px;
            font-size: 0.8em;
        }}
        .ai-badge {{
            background: #e74c3c;
            color: white;
            padding: 2px 6px;
            border-radius: 10px;
            font-size: 0.7em;
            margin-left: 5px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 AI应用雷达 - 本地测试</h1>
            <p>本地测试环境 - 模拟AI项目数据</p>
            <p><small>更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</small></p>
        </div>
        
        <h2>最新项目 ({len(items)} 项)</h2>
        
        {''.join(generate_item_html(item) for item in items)}
    </div>
</body>
</html>"""
    
    return html

def generate_item_html(item):
    """生成单个项目的HTML"""
    tags_html = ''
    if item['tags']:
        try:
            tags = json.loads(item['tags']) if isinstance(item['tags'], str) else item['tags']
            tags_html = '<div class="tags">' + ''.join(
                f'<span class="tag">{tag}</span>' for tag in tags
            ) + '</div>'
        except:
            pass
    
    return f"""
<div class="item">
    <h3>
        <a href="{item['url']}" target="_blank">{item['title']}</a>
        <span class="ai-badge">AI</span>
    </h3>
    
    <p>{item['description']}</p>
    
    <div class="meta">
        作者: {item['author']} | 
        语言: {item['language']} | 
        ⭐ {item['stars']} | 
        🍴 {item['forks']} | 
        来源: {item['source']}
    </div>
    
    {tags_html}
</div>
"""

def main():
    """主函数"""
    print("🚀 AI应用雷达 - 本地测试环境")
    print("=" * 50)
    
    # 创建爬虫
    crawler = SimpleCrawler()
    
    # 添加测试数据
    print("📊 添加测试数据...")
    count = crawler.crawl_mock_data()
    
    # 获取数据
    items = crawler.get_recent_items()
    print(f"📋 获取到 {len(items)} 条数据")
    
    # 生成HTML
    print("🌐 生成网页...")
    html = generate_html(items)
    
    # 保存HTML
    Path("static").mkdir(exist_ok=True)
    with open("static/index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("✅ 网页已生成: static/index.html")
    
    # 启动HTTP服务器
    server = SimpleHTTPServer(port=8000)
    server.start()
    
    print("\n🎯 本地测试环境已就绪！")
    print("📱 打开浏览器访问: http://localhost:8000")
    print("\n🛑 按 Ctrl+C 停止服务器")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        server.stop()
        print("\n👋 测试完成！")

if __name__ == "__main__":
    main()