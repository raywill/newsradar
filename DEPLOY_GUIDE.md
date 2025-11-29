# 🚀 GitHub部署指南

本指南将帮助您将NewsRadar系统部署到GitHub并使用GitHub Actions实现自动更新。

## 📋 部署前准备

### 1. 创建GitHub仓库
1. 登录GitHub
2. 创建新的公开仓库（建议命名为 `newsradar`）
3. 将本地代码推送到仓库

### 2. 启用GitHub Pages
1. 进入仓库的 **Settings** → **Pages**
2. 选择 **Deploy from a branch**
3. 选择 **gh-pages** 分支和 **/(root)** 目录
4. 保存设置

### 3. 配置仓库权限
确保仓库有以下权限：
- **Actions**: Read and write permissions
- **Contents**: Read and write permissions
- **Pages**: Read and write permissions

## 🔧 配置步骤

### 1. 推送代码到GitHub
```bash
# 初始化git仓库（如果还没有）
git init
git add .
git commit -m "Initial commit: NewsRadar AI新闻聚合系统"

# 添加远程仓库
git remote add origin https://github.com/YOUR_USERNAME/newsradar.git

# 推送代码
git branch -M main
git push -u origin main
```

### 2. 验证GitHub Actions
1. 推送代码后，进入 **Actions** 标签页
2. 应该能看到 "爬取数据并部署" 工作流正在运行
3. 等待工作流完成（约5-10分钟）

### 3. 访问部署的网站
工作流完成后，可以通过以下方式访问：
- **GitHub Pages URL**: `https://YOUR_USERNAME.github.io/newsradar/`
- **自定义域名**（可选）：在仓库设置中配置

## ⚙️ 定时任务配置

### 默认定时设置
- **每天8:00 AM**（北京时间）
- **每天8:00 PM**（北京时间）
- **手动触发**：随时可以在Actions页面手动运行

### 修改定时频率
编辑 `.github/workflows/crawl-and-deploy.yml`：

```yaml
# 每小时运行一次
- cron: '0 * * * *'

# 每6小时运行一次
- cron: '0 */6 * * *'

# 每天凌晨2点运行
- cron: '0 18 * * *'  # UTC时间18:00 = 北京时间2:00
```

## 🔍 监控和调试

### 1. 查看运行状态
- **Actions页面**: 查看所有工作流运行记录
- **Artifacts**: 下载每次运行的数据和日志

### 2. 调试网络问题
工作流包含网络诊断步骤，可以查看：
- DNS解析状态
- 网络连接测试结果
- 详细的错误日志

### 3. 常见问题解决

#### 网络连接超时
- 检查GitHub Actions的运行环境网络状态
- 考虑使用代理或VPN（需要额外配置）

#### 权限问题
确保仓库设置中启用了：
- **Settings** → **Actions** → **General** → **Workflow permissions**
- 选择 **Read and write permissions**

#### 内存不足
如果爬虫运行缓慢，可以：
- 减少每次爬取的文章数量
- 在配置文件中调整 `max_items` 参数

## 📊 数据管理

### 数据存储
- **数据库**: `data/newsradar.db`（SQLite）
- **网页文件**: `static/` 目录
- **日志文件**: `logs/` 目录

### 数据保留
- **Artifacts**: 保留30天
- **GitHub Pages**: 永久保留最新版本
- **数据库**: 每次更新都会增量添加

## 🎯 自定义配置

### 1. 添加新的数据源
在 `src/datasources/` 目录下添加新的插件，工作流会自动包含。

### 2. 修改爬取频率
编辑 `.github/workflows/crawl-and-deploy.yml` 中的 `cron` 表达式。

### 3. 配置自定义域名
1. 在仓库设置中添加自定义域名
2. 在DNS提供商处配置CNAME记录指向 `YOUR_USERNAME.github.io`

## 📈 性能优化

### 1. 缓存依赖
工作流已配置Python依赖缓存，加速构建。

### 2. 并行处理
考虑使用GitHub Actions的矩阵策略并行处理多个数据源。

### 3. 资源限制
GitHub Actions免费版限制：
- 运行时间：2000分钟/月
- 存储：500MB
- 并发作业：20个

## 🔐 安全配置

### 1. Secrets管理
如需使用API密钥，在仓库设置中添加：
- **Settings** → **Secrets and variables** → **Actions**
- 添加 `OPENAI_API_KEY` 等敏感信息

### 2. 分支保护
建议设置分支保护规则：
- 要求pull request审查
- 要求状态检查通过

## 📞 获取帮助

如果遇到问题：
1. 检查 **Actions** 页面的错误日志
2. 查看生成的 `crawl_report.md` 文件
3. 提交Issue到GitHub仓库

## ✅ 验证部署成功

部署成功后，您应该看到：
1. **Actions** 页面显示绿色✅的完成状态
2. **GitHub Pages** 显示网站已发布
3. **Artifacts** 中包含最新的爬取数据
4. 网站可以正常访问并显示最新内容