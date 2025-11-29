-- AI应用跟踪数据库schema
-- 简化版本，移除外键依赖

-- 主内容表
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    url TEXT,
    source TEXT NOT NULL,
    content_type TEXT DEFAULT 'repository',
    language TEXT,
    stars INTEGER DEFAULT 0,
    forks INTEGER DEFAULT 0,
    author TEXT,
    tags TEXT, -- JSON格式存储标签
    published_at TIMESTAMP,
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_ai_related BOOLEAN DEFAULT 1
);

-- 去重索引
CREATE UNIQUE INDEX IF NOT EXISTS idx_items_url ON items(url);
CREATE INDEX IF NOT EXISTS idx_items_discovered ON items(discovered_at);
CREATE INDEX IF NOT EXISTS idx_items_published ON items(published_at);
CREATE INDEX IF NOT EXISTS idx_items_source ON items(source);

-- 历史快照表
CREATE TABLE IF NOT EXISTS daily_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_date DATE NOT NULL,
    total_items INTEGER DEFAULT 0,
    new_items INTEGER DEFAULT 0,
    data_sources TEXT, -- JSON格式存储各数据源统计
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);