import os
import logging
from datetime import datetime, date, timedelta
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

from ..database.db_manager import DatabaseManager
from ..config import STATIC_DIR, WEB_DIR

logger = logging.getLogger(__name__)

class WebGenerator:
    """网页生成器"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.templates_dir = WEB_DIR / "templates"
        self.output_dir = STATIC_DIR
        
        # 确保目录存在
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化Jinja2
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=True
        )
    
    def generate_all(self):
        """生成所有页面"""
        self._create_templates()
        self.generate_index()
        self.generate_history_pages()
        logger.info("所有页面生成完成")
    
    def generate_index(self):
        """生成首页"""
        try:
            # 获取最近的项目
            recent_items = self.db.get_recent_items(limit=100)
            daily_stats = self.db.get_daily_stats()
            
            # 按source分组渲染
            items_by_source = {}
            for item in recent_items:
                source = item['source']
                if source not in items_by_source:
                    items_by_source[source] = []
                items_by_source[source].append(item)
            
            # 为每个source生成渲染内容
            rendered_content = {}
            for source, items in items_by_source.items():
                rendered_content[source] = self._render_items_by_source(source, items)
            
            template = self.jinja_env.get_template('index.html')
            html = template.render(
                items=recent_items,
                items_by_source=items_by_source,
                rendered_content=rendered_content,
                stats=daily_stats,
                last_updated=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                total_items=len(recent_items)
            )
            
            output_path = self.output_dir / "index.html"
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html)
            
            logger.info(f"首页生成完成: {output_path}")
            
        except Exception as e:
            logger.error(f"生成首页失败: {e}")
    
    def _render_items_by_source(self, source: str, items: List[Dict[str, Any]]) -> str:
        """按source渲染项目"""
        if not items:
            return ""
        
        # 使用默认渲染器渲染
        from src.datasources.renderer import DefaultRenderer
        renderer = DefaultRenderer()
        return renderer.render_list(items)
    
    def generate_history_pages(self, days_back: int = 7):
        """生成历史页面"""
        try:
            for i in range(days_back):
                target_date = date.today() - timedelta(days=i)
                items = self.db.get_items_by_date(target_date)
                
                if items:  # 只有有数据才生成页面
                    template = self.jinja_env.get_template('history.html')
                    html = template.render(
                        items=items,
                        date=target_date.strftime('%Y-%m-%d'),
                        total_items=len(items)
                    )
                    
                    filename = f"{target_date.strftime('%Y-%m-%d')}.html"
                    output_path = self.output_dir / filename
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(html)
                    
                    logger.info(f"历史页面生成完成: {filename}")
        
        except Exception as e:
            logger.error(f"生成历史页面失败: {e}")
    
    def _create_templates(self):
        """创建模板文件"""
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建基础模板
        base_template = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}AI应用雷达 - 最新AI项目追踪{% endblock %}</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f5f5f5;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        .header {
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
        }
        .item {
            background: white;
            margin-bottom: 15px;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }
        .item:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.15);
        }
        .item h3 {
            margin: 0 0 10px 0;
            color: #2c3e50;
        }
        .item a {
            color: #3498db;
            text-decoration: none;
        }
        .item a:hover {
            text-decoration: underline;
        }
        .meta {
            color: #7f8c8d;
            font-size: 0.9em;
            margin: 5px 0;
        }
        .tags {
            margin-top: 10px;
        }
        .tag {
            display: inline-block;
            background: #ecf0f1;
            color: #2c3e50;
            padding: 3px 8px;
            margin: 2px;
            border-radius: 12px;
            font-size: 0.8em;
        }
        .ai-badge {
            background: #e74c3c;
            color: white;
            padding: 2px 6px;
            border-radius: 10px;
            font-size: 0.7em;
            margin-left: 5px;
        }
        .nav {
            margin-bottom: 20px;
        }
        .nav a {
            margin-right: 15px;
            color: #3498db;
            text-decoration: none;
        }
        .nav a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        {% block content %}{% endblock %}
    </div>
</body>
</html>"""
        
        base_path = self.templates_dir / "base.html"
        if not base_path.exists():
            with open(base_path, 'w', encoding='utf-8') as f:
                f.write(base_template)
        
        # 创建首页模板
        index_template = """{% extends "base.html" %}

{% block content %}
<div class="header">
    <h1>🤖 AI应用雷达</h1>
    <p>自动追踪最新的AI项目、工具和技术</p>
    <p><small>最后更新: {{ last_updated }}</small></p>
</div>

<div class="nav">
    <a href="/">最新项目</a>
    {% for date_str in stats.keys() %}
    <a href="/{{ date_str }}.html">{{ date_str }}</a>
    {% endfor %}
</div>

{% if stats %}
<div class="stats">
    {% for date_str, source_data in stats.items() %}
    <div class="stat-card">
        <h3>{{ date_str }}</h3>
        {% for source, types in source_data.items() %}
        <div>{{ source }}: {{ types.values()|sum }} 项</div>
        {% endfor %}
    </div>
    {% endfor %}
</div>
{% endif %}

<h2>最新发现 ({{ total_items }} 项)</h2>

{% for item in items %}
<div class="item">
    <h3>
        <a href="{{ item.url }}" target="_blank">{{ item.title }}</a>
        {% if item.is_ai_related %}
        <span class="ai-badge">AI</span>
        {% endif %}
    </h3>
    
    {% if item.description %}
    <p>{{ item.description }}</p>
    {% endif %}
    
    <div class="meta">
        {% if item.author %}作者: {{ item.author }} | {% endif %}
        {% if item.language %}语言: {{ item.language }} | {% endif %}
        {% if item.stars %}⭐ {{ item.stars }} | {% endif %}
        {% if item.forks %}🍴 {{ item.forks }} | {% endif %}
        来源: {{ item.source_name }} | 
        发现时间: {{ item.discovered_at[:10] }}
    </div>
    
    {% if item.tags %}
    <div class="tags">
        {% for tag in item.tags %}
        <span class="tag">{{ tag }}</span>
        {% endfor %}
    </div>
    {% endif %}
</div>
{% endfor %}
{% endblock %}"""
        
        index_path = self.templates_dir / "index.html"
        if not index_path.exists():
            with open(index_path, 'w', encoding='utf-8') as f:
                f.write(index_template)
        
        # 创建历史页面模板
        history_template = """{% extends "base.html" %}

{% block title %}AI应用雷达 - {{ date }} 历史记录{% endblock %}

{% block content %}
<div class="header">
    <h1>📅 {{ date }} 的历史记录</h1>
    <p>共发现 {{ total_items }} 个AI相关项目</p>
</div>

<div class="nav">
    <a href="/">返回最新</a>
</div>

{% for item in items %}
<div class="item">
    <h3>
        <a href="{{ item.url }}" target="_blank">{{ item.title }}</a>
        {% if item.is_ai_related %}
        <span class="ai-badge">AI</span>
        {% endif %}
    </h3>
    
    {% if item.description %}
    <p>{{ item.description }}</p>
    {% endif %}
    
    <div class="meta">
        {% if item.author %}作者: {{ item.author }} | {% endif %}
        {% if item.language %}语言: {{ item.language }} | {% endif %}
        {% if item.stars %}⭐ {{ item.stars }} | {% endif %}
        {% if item.forks %}🍴 {{ item.forks }} | {% endif %}
        来源: {{ item.source_name }}
    </div>
    
    {% if item.tags %}
    <div class="tags">
        {% for tag in item.tags %}
        <span class="tag">{{ tag }}</span>
        {% endfor %}
    </div>
    {% endif %}
</div>
{% endfor %}
{% endblock %}"""
        
        history_path = self.templates_dir / "history.html"
        if not history_path.exists():
            with open(history_path, 'w', encoding='utf-8') as f:
                f.write(history_template)