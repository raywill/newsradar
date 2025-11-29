# GitHub Trending 数据源插件
# 这是一个完全独立的数据源插件，可以独立安装和使用

# 插件元信息
PLUGIN_INFO = {
    'name': 'github_trending',
    'version': '1.0.0',
    'description': 'GitHub Trending 数据源插件',
    'author': 'AI Radar Team',
    'class': None  # 将在运行时设置
}

# 延迟导入避免循环引用
def get_plugin_class():
    """获取插件类"""
    from .plugin import GitHubTrendingPlugin
    return GitHubTrendingPlugin

PLUGIN_INFO['class'] = get_plugin_class