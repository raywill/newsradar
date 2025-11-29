import sqlite3
import json
import logging
from datetime import datetime, date
from pathlib import Path
from typing import List, Dict, Any, Optional

from ..config import DATABASE_PATH

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str = None):
        self.db_path = str(db_path or DATABASE_PATH)
        self.init_database()
    
    def init_database(self):
        """初始化数据库"""
        # 确保数据目录存在
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # 执行schema
        schema_path = Path(__file__).parent / "schema.sql"
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema = f.read()
        
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript(schema)
            conn.commit()
    
    def get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def insert_item(self, item: Dict[str, Any]) -> bool:
        """插入新项目，如果已存在则跳过"""
        try:
            with self.get_connection() as conn:
                # 插入数据（简化版本）
                conn.execute("""
                    INSERT OR IGNORE INTO items (
                        title, description, url, source, content_type,
                        language, stars, forks, author, tags, published_at, is_ai_related
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    item.get('title'),
                    item.get('description'),
                    item.get('url'),
                    item.get('source', 'unknown'),
                    item.get('content_type', 'repository'),
                    item.get('language'),
                    item.get('stars', 0),
                    item.get('forks', 0),
                    item.get('author'),
                    json.dumps(item.get('tags', [])),
                    item.get('published_at'),
                    item.get('is_ai_related', True)
                ))
                conn.commit()
                return conn.total_changes > 0
        except Exception as e:
            logger.error(f"插入数据失败: {e}")
            return False
    
    def get_recent_items(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取最近的项目"""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT * FROM items
                ORDER BY discovered_at DESC
                LIMIT ?
            """, (limit,))
            
            items = []
            for row in cursor.fetchall():
                item = dict(row)
                item['tags'] = json.loads(item['tags'] or '[]')
                items.append(item)
            return items
    
    def get_items_by_date(self, target_date: date) -> List[Dict[str, Any]]:
        """获取指定日期的项目"""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT * FROM items
                WHERE DATE(discovered_at) = ?
                ORDER BY discovered_at DESC
            """, (target_date.isoformat(),))
            
            items = []
            for row in cursor.fetchall():
                item = dict(row)
                item['tags'] = json.loads(item['tags'] or '[]')
                items.append(item)
            return items
    
    def get_daily_stats(self) -> Dict[str, Any]:
        """获取每日统计"""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    DATE(discovered_at) as date,
                    COUNT(*) as count,
                    source,
                    content_type
                FROM items
                WHERE DATE(discovered_at) >= DATE('now', '-7 days')
                GROUP BY date, source, content_type
                ORDER BY date DESC
            """)
            
            stats = {}
            for row in cursor.fetchall():
                date_str = row['date']
                if date_str not in stats:
                    stats[date_str] = {}
                
                source = row['source']
                if source not in stats[date_str]:
                    stats[date_str][source] = {}
                
                content_type = row['content_type']
                stats[date_str][source][content_type] = row['count']
            
            return stats
    
    # 辅助方法已移除，因为使用了简化的schema
    
    def create_daily_snapshot(self) -> bool:
        """创建每日快照"""
        try:
            today = date.today()
            
            with self.get_connection() as conn:
                # 获取今日统计
                cursor = conn.execute("""
                    SELECT 
                        COUNT(*) as total,
                        COUNT(CASE WHEN DATE(discovered_at) = ? THEN 1 END) as new_items,
                        source,
                        COUNT(*) as source_count
                    FROM items
                    GROUP BY source
                """, (today.isoformat(),))
                
                source_stats = {}
                total_items = 0
                new_items = 0
                
                for row in cursor.fetchall():
                    source_stats[row['source']] = row['source_count']
                    total_items += row['source_count']
                    new_items += row['new_items'] if row['new_items'] else 0
                
                # 插入快照
                conn.execute("""
                    INSERT OR IGNORE INTO daily_snapshots (
                        snapshot_date, total_items, new_items, data_sources
                    ) VALUES (?, ?, ?, ?)
                """, (
                    today.isoformat(),
                    total_items,
                    new_items,
                    json.dumps(source_stats)
                ))
                conn.commit()
                return True
                
        except Exception as e:
            logger.error(f"创建每日快照失败: {e}")
            return False