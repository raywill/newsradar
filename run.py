#!/usr/bin/env python3
"""
AI应用雷达 - 主运行脚本
"""

import sys
import os
import logging
import argparse
from pathlib import Path

# 添加src到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.crawler import NewsRadarCrawler
from src.web.generator import WebGenerator
from src.config import PLUGIN_CONFIG

def setup_logging():
    """设置日志"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "newsradar.log"),
            logging.StreamHandler()
        ]
    )

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='AI应用雷达 - 自动追踪最新AI项目')
    parser.add_argument('--crawl', action='store_true', help='运行爬虫')
    parser.add_argument('--generate', action='store_true', help='生成网页')
    parser.add_argument('--all', action='store_true', help='运行完整流程')
    parser.add_argument('--serve', action='store_true', help='启动本地服务器')
    
    args = parser.parse_args()
    
    if not any([args.crawl, args.generate, args.all, args.serve]):
        args.all = True  # 默认运行完整流程
    
    setup_logging()
    
    try:
        if args.crawl or args.all:
            print("🤖 开始爬取数据...")
            crawler = NewsRadarCrawler(PLUGIN_CONFIG)
            results = crawler.crawl_all()
            print(f"✅ 爬取完成: 新增 {results['new_items']} 条数据")
        
        if args.generate or args.all:
            print("🌐 开始生成网页...")
            generator = WebGenerator()
            generator.generate_all()
            print("✅ 网页生成完成")
        
        if args.serve:
            print("🚀 启动本地服务器...")
            import http.server
            import socketserver
            
            os.chdir("static")
            PORT = 8000
            
            Handler = http.server.SimpleHTTPRequestHandler
            with socketserver.TCPServer(("", PORT), Handler) as httpd:
                print(f"✅ 服务器运行在 http://localhost:{PORT}")
                print("按 Ctrl+C 停止")
                httpd.serve_forever()
    
    except KeyboardInterrupt:
        print("\n👋 用户中断")
    except Exception as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()