import logging
import schedule
import time
from datetime import datetime
from typing import List, Dict, Any

from .database.db_manager import DatabaseManager
from .datasources.plugin_manager import PluginManager

logger = logging.getLogger(__name__)

class NewsRadarCrawler:
    """主爬虫类，使用插件系统"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.db = DatabaseManager()
        self.plugin_manager = PluginManager()
        self.config = config or {}
    
    def crawl_all(self) -> Dict[str, Any]:
        """爬取所有启用的插件"""
        results = {
            'timestamp': datetime.now().isoformat(),
            'plugins': {},
            'total_items': 0,
            'new_items': 0
        }
        
        # 获取所有启用的插件
        plugins = self.plugin_manager.get_enabled_plugins(self.config)
        
        if not plugins:
            logger.warning("没有启用的插件")
            return results
        
        logger.info(f"开始爬取 {len(plugins)} 个插件")
        
        for plugin in plugins:
            try:
                items = plugin.fetch_and_normalize()
                inserted_count = 0
                
                for item in items:
                    if self.db.insert_item(item):
                        inserted_count += 1
                
                plugin_name = plugin.name
                results['plugins'][plugin_name] = {
                    'total_fetched': len(items),
                    'new_inserted': inserted_count,
                    'status': 'success'
                }
                
                results['total_items'] += len(items)
                results['new_items'] += inserted_count
                
                logger.info(f"插件 {plugin_name}: 获取 {len(items)} 条，新增 {inserted_count} 条")
                
            except Exception as e:
                logger.error(f"插件 {plugin.name} 爬取失败: {e}")
                results['plugins'][plugin.name] = {
                    'total_fetched': 0,
                    'new_inserted': 0,
                    'status': 'error',
                    'error': str(e)
                }
        
        # 创建每日快照
        self.db.create_daily_snapshot()
        
        logger.info(f"爬取完成: 总共 {results['total_items']} 条，新增 {results['new_items']} 条")
        return results
    
    def list_plugins(self) -> List[Dict[str, Any]]:
        """列出所有可用插件"""
        return self.plugin_manager.list_plugins()
    
    def get_recent_items(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取最近的项目"""
        return self.db.get_recent_items(limit)
    
    def get_daily_stats(self) -> Dict[str, Any]:
        """获取每日统计"""
        return self.db.get_daily_stats()
    
    def schedule_crawling(self, interval_hours: int = 6):
        """设置定时爬取"""
        schedule.every(interval_hours).hours.do(self.crawl_all)
        logger.info(f"已设置每 {interval_hours} 小时自动爬取")
        
        while True:
            schedule.run_pending()
            time.sleep(60)

# 插件配置示例
PLUGIN_CONFIG_EXAMPLE = {
    'github_trending': {
        'enabled': True,
        'period': 'daily',
        'languages': ['python', 'javascript', 'rust', 'typescript'],
        'max_items': 50,
        'timeout': 30
    }
}