# 🚀 本地测试指南

## 快速开始（3种方式）

### 方式1：零依赖测试（推荐）
使用Python内置库，无需安装任何依赖：

```bash
# 直接运行本地测试
python3 local_test.py
```

运行后：
- ✅ 自动创建测试数据
- ✅ 生成HTML页面
- ✅ 启动HTTP服务器
- 🌐 访问 http://localhost:8000

### 方式2：完整功能测试
安装依赖后使用完整功能：

```bash
# 安装依赖
pip3 install -r requirements.txt

# 运行完整测试
python3 run.py

# 启动本地服务器
python3 run.py --serve
```

### 方式3：一键安装脚本
```bash
# 运行安装脚本
./setup.sh
```

## 📋 测试数据

本地测试会自动生成以下模拟数据：

| 项目名称 | 描述 | Stars | 标签 |
|----------|------|-------|------|
| LangChain | LLM应用开发框架 | 91,234 | llm, ai, nlp |
| AutoGPT | 自主AI代理 | 167,890 | autonomous, gpt, agent |
| Stable Diffusion WebUI | 图像生成工具 | 134,567 | stable-diffusion, image-generation |

## 🌐 访问测试

启动后，你可以通过以下方式访问：

1. **浏览器访问**：http://localhost:8000
2. **命令行测试**：
   ```bash
   curl http://localhost:8000
   ```
3. **手机访问**：使用同一局域网的设备访问你的IP地址

## 🔧 常见问题解决

### Python版本问题
```bash
# 检查Python版本
python3 --version

# 如果版本过低，使用python3.9+
python3.9 local_test.py
```

### 端口占用
如果8000端口被占用，修改local_test.py中的端口：
```python
server = SimpleHTTPServer(port=8080)  # 改为其他端口
```

### 权限问题
```bash
# 给脚本执行权限
chmod +x local_test.py
chmod +x setup.sh
```

## 📊 测试验证

运行成功后，你应该看到：

```
🚀 AI应用雷达 - 本地测试环境
==================================================
📊 添加测试数据...
✅ 已添加 3 条测试数据
📋 获取到 3 条数据
🌐 生成网页...
✅ 网页已生成: static/index.html
🌐 HTTP服务器启动在 http://localhost:8000

🎯 本地测试环境已就绪！
📱 打开浏览器访问: http://localhost:8000
🛑 按 Ctrl+C 停止服务器
```

## 🎯 下一步

本地测试成功后，你可以：

1. **修改数据源**：编辑 `local_test.py` 添加更多测试数据
2. **自定义样式**：修改HTML模板样式
3. **添加真实数据**：安装依赖后运行完整爬虫
4. **部署到GitHub**：按照README.md的部署指南

## 🆘 故障排除

如果出现问题：

1. **检查Python版本**：确保Python 3.6+
2. **检查端口**：确认8000端口未被占用
3. **查看错误信息**：终端会显示详细错误
4. **使用测试脚本**：运行 `python3 test_simple.py` 检查基础功能