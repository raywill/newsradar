#!/usr/bin/env python3
"""
网络连接测试脚本
用于诊断HackerNews访问问题
"""

import requests
import socket
import time
import logging

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_network_connectivity():
    """测试网络连接性"""
    
    test_urls = [
        'https://news.ycombinator.com',
        'https://httpbin.org/ip',
        'https://api.github.com',
        'https://www.google.com'
    ]
    
    for url in test_urls:
        logger.info(f"测试连接: {url}")
        try:
            # 创建会话并禁用系统代理
            session = requests.Session()
            session.trust_env = False
            
            response = session.get(url, timeout=10)
            logger.info(f"✅ {url}: {response.status_code}")
            
        except requests.exceptions.ConnectTimeout:
            logger.error(f"❌ {url}: 连接超时")
        except requests.exceptions.ConnectionError as e:
            logger.error(f"❌ {url}: 连接错误 - {e}")
        except Exception as e:
            logger.error(f"❌ {url}: 其他错误 - {e}")

def test_dns_resolution():
    """测试DNS解析"""
    domains = [
        'news.ycombinator.com',
        'httpbin.org',
        'api.github.com',
        'www.google.com'
    ]
    
    for domain in domains:
        try:
            ip = socket.gethostbyname(domain)
            logger.info(f"🔍 {domain} -> {ip}")
        except Exception as e:
            logger.error(f"❌ DNS解析失败 {domain}: {e}")

def test_with_different_configs():
    """测试不同配置"""
    
    configs = [
        {"name": "默认配置", "session_config": {}},
        {"name": "禁用代理", "session_config": {"trust_env": False}},
        {"name": "浏览器UA", "session_config": {
            "headers": {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        }},
    ]
    
    for config in configs:
        logger.info(f"测试配置: {config['name']}")
        try:
            session = requests.Session()
            
            if "trust_env" in config["session_config"]:
                session.trust_env = config["session_config"]["trust_env"]
            
            if "headers" in config["session_config"]:
                session.headers.update(config["session_config"]["headers"])
            
            response = session.get('https://news.ycombinator.com', timeout=10)
            logger.info(f"✅ {config['name']}: {response.status_code}")
            
        except Exception as e:
            logger.error(f"❌ {config['name']}: {e}")

if __name__ == "__main__":
    print("=== 网络连接诊断测试 ===")
    
    print("\n1. DNS解析测试:")
    test_dns_resolution()
    
    print("\n2. 网络连接测试:")
    test_network_connectivity()
    
    print("\n3. 不同配置测试:")
    test_with_different_configs()
    
    print("\n=== 测试完成 ===")