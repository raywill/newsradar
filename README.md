# 🤖 AI应用雷达 (AI News Radar)

自动追踪最新的AI项目、工具和技术，从多个数据源实时获取信息并生成可视化报告。

## 🎯 功能特性

- **多数据源支持**: GitHub Trending、Hugging Face、arXiv、Product Hunt等
- **智能过滤**: 自动识别AI相关项目
- **实时更新**: 每6小时自动爬取最新数据
- **可视化展示**: 简洁美观的网页界面
- **历史记录**: 按日期保存历史数据
- **插件架构**: 易于扩展新的数据源

## 🚀 快速开始

### 本地运行

1. **克隆项目**
   ```bash
   git clone https://github.com/your-username/ai-news-radar.git
   cd ai-news-radar
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **运行完整流程**
   ```bash
   python run.py
   ```

4. **启动本地服务器**
   ```bash
   python run.py --serve
   # 访问 http://localhost:8000
   ```

### 单独运行

```bash
# 只运行爬虫
python run.py --crawl

# 只生成网页
python run.py --generate
```

## 📊 数据源

### 已支持
- ✅ **GitHub Trending**: Python、JavaScript、Rust、TypeScript等语言的每日/每周趋势

### 计划中
- 🔄 Hugging Face Models
- 🔄 arXiv论文
- 🔄 Product Hunt
- 🔄 Hacker News
- 🔄 Twitter/X KOL动态

## 🏗️ 项目结构

```
ai-news-radar/
├── src/
│   ├── datasources/          # 数据源插件
│   │   ├── base.py          # 数据源基类
│   │   └── github_trending.py
│   ├── database/            # 数据库管理
│   │   ├── db_manager.py
│   │   └── schema.sql
│   ├── web/                 # 网页生成
│   │   └── generator.py
│   ├── config.py           # 配置文件
│   └── crawler.py          # 主爬虫
├── static/                 # 生成的网页文件
├── data/                   # SQLite数据库
├── logs/                   # 日志文件
├── .github/workflows/      # GitHub Actions
├── run.py                 # 主运行脚本
└── requirements.txt       # Python依赖
```

## ⚙️ 配置

编辑 `src/config.py` 文件来自定义配置：

```python
# 数据源配置
DATASOURCES = {
    'github_trending': {
        'enabled': True,
        'period': 'daily',  # daily 或 weekly
        'languages': ['python', 'javascript', 'rust', 'typescript']
    }
}
```

## 🌐 GitHub Pages部署

### 一键部署

1. **创建仓库**
   ```bash
   # 在GitHub上创建新仓库后
   git remote add origin https://github.com/YOUR_USERNAME/newsradar.git
   git branch -M main
   git push -u origin main
   ```

2. **启用GitHub Pages**
   - 进入仓库 **Settings** → **Pages**
   - 选择 **Deploy from a branch**
   - 选择 **gh-pages** 分支和 **/(root)** 目录
   - 保存设置

3. **自动运行**
   - **每天8:00和20:00**（北京时间）自动爬取
   - 推送代码时自动更新
   - 可手动触发 **Actions** → **爬取数据并部署**

### 访问网站
- **GitHub Pages**: `https://YOUR_USERNAME.github.io/newsradar/`
- **自定义域名**: 支持配置自定义域名

### 监控状态
- **Actions页面**: 查看运行日志和状态
- **Artifacts**: 下载每次爬取的数据和日志
- **Issues**: 查看自动生成的爬取报告

📖 **详细部署指南**: 查看 [DEPLOY_GUIDE.md](DEPLOY_GUIDE.md)

## 🔧 添加新数据源

1. 创建新的数据源类继承 `BaseDataSource`
2. 实现 `fetch()` 和 `is_enabled()` 方法
3. 在 `crawler.py` 中注册新数据源

示例：
```python
from src.datasources.base import BaseDataSource

class MyDataSource(BaseDataSource):
    def fetch(self):
        # 实现数据获取逻辑
        return [...]
    
    def is_enabled(self):
        return True
```

## 📈 数据格式

每个数据项包含以下字段：
- `title`: 项目标题
- `description`: 项目描述
- `url`: 项目链接
- `source`: 数据源名称
- `content_type`: 内容类型 (repository, paper, product等)
- `language`: 编程语言
- `stars`: star数量
- `forks`: fork数量
- `author`: 作者
- `tags`: 标签列表
- `is_ai_related`: 是否AI相关

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License