"""
Hugging Face 博客插件配置示例
"""

# 插件配置示例
HUGGINGFACE_BLOG_CONFIG = {
    'huggingface_blog': {
        'enabled': True,
        'max_items': 20,
        'timeout': 30,
        'keywords': [
            'AI', 'machine learning', 'transformer', 'model', 'research',
            'robotics', 'leRobot', 'diffusion', 'llm', 'dataset',
            'training', 'fine-tune', 'inference', 'api', 'hub'
        ],
        'enable_ai_filter': True,
        'user_agent': 'HuggingFace-Blog-Bot/1.0'
    }
}

# 使用示例
if __name__ == "__main__":
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
    
    from src.datasources.plugin_manager import PluginManager
    
    # 创建插件管理器
    manager = PluginManager()
    
    # 获取启用的插件
    plugins = manager.get_enabled_plugins(HUGGINGFACE_BLOG_CONFIG)
    
    print("🔌 已启用的插件:")
    for plugin in plugins:
        if hasattr(plugin, 'company_name') and 'huggingface' in plugin.name.lower():
            print(f"✅ {plugin.name}: {plugin.company_name} 博客")
        elif 'huggingface' in plugin.name.lower():
            print(f"✅ {plugin.name}: 已启用")
            
    # 测试 Hugging Face 博客插件
    huggingface_blog_plugin = next((p for p in plugins if 'huggingface_blog' in p.name), None)
    if huggingface_blog_plugin:
        print(f"\n🎯 Hugging Face 博客插件已配置:")
        print(f"   URL: {huggingface_blog_plugin.blog_url}")
        print(f"   最大文章数: {huggingface_blog_plugin.config.get('max_items', 20)}")
        print(f"   超时时间: {huggingface_blog_plugin.config.get('timeout', 30)}s")
        print(f"   关键词: {huggingface_blog_plugin.config.get('keywords', [])}")
    else:
        print("❌ 未找到 Hugging Face 博客插件")