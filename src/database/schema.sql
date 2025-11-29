-- AI应用跟踪数据库schema - 重构版本
-- 支持插件自主渲染和灵活metadata存储

-- 主内容表 - 重构为更灵活的结构
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    url TEXT NOT NULL,
    source TEXT NOT NULL,
    content_type TEXT DEFAULT 'item',
    published_at TIMESTAMP,
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata TEXT -- JSON格式存储插件特定数据
);

-- 更新索引以支持新结构
CREATE INDEX IF NOT EXISTS idx_items_source ON items(source);
CREATE INDEX IF NOT EXISTS idx_items_discovered ON items(discovered_at);
CREATE INDEX IF NOT EXISTS idx_items_published ON items(published_at);

-- 兼容性视图（可选，用于向后兼容）
CREATE VIEW IF NOT EXISTS items_legacy AS
SELECT 
    id,
    title,
    description,
    url,
    source,
    content_type,
    published_at,
    discovered_at,
    metadata
FROM items;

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