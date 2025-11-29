import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 数据库配置
DATABASE_PATH = PROJECT_ROOT / "data" / "newsradar.db"

# 静态文件目录
STATIC_DIR = PROJECT_ROOT / "static"
WEB_DIR = PROJECT_ROOT / "src" / "web"

# 日志配置
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "newsradar.log"

# 插件配置 - 每个插件独立配置
PLUGIN_CONFIG = {
    'github_trending': {
        'enabled': True,
        'period': 'daily',
        'languages': ['python', 'javascript', 'rust', 'typescript'],
        'max_items': 50,
        'timeout': 30
    }
}