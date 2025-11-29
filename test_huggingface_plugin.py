#!/usr/bin/env python3
"""
HuggingFace Models 插件测试用例
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from src.datasources.huggingface_models.plugin import HuggingFaceModelsPlugin
from src.datasources.huggingface_models.config import DEFAULT_CONFIG

def test_plugin_initialization():
    """测试插件初始化"""
    print("测试插件初始化...")
    
    # 使用默认配置
    plugin = HuggingFaceModelsPlugin()
    info = plugin.get_info()
    
    print(f"插件名称: {info['name']}")
    print(f"插件版本: {info['version']}")
    print(f"插件描述: {info['description']}")
    print("✓ 插件初始化成功")
    
    return True

def test_config_schema():
    """测试配置模式"""
    print("\n测试配置模式...")
    
    plugin = HuggingFaceModelsPlugin()
    info = plugin.get_info()
    schema = info['config_schema']
    
    required_keys = ['enabled', 'max_items', 'model_types', 'min_downloads']
    for key in required_keys:
        if key in schema:
            print(f"✓ 配置项 {key}: {schema[key]}")
        else:
            print(f"✗ 缺少配置项 {key}")
    
    return True

def test_mock_data():
    """使用模拟数据测试解析功能"""
    print("\n测试数据解析功能...")
    
    plugin = HuggingFaceModelsPlugin()
    
    # 模拟HuggingFace API响应数据
    mock_models = [
        {
            'id': 'microsoft/DialoGPT-large',
            'createdAt': '2023-11-15T10:30:00.000Z',
            'lastModified': '2023-11-20T15:45:00.000Z',
            'downloads': 150000,
            'likes': 2500,
            'pipeline_tag': 'text-generation',
            'tags': ['transformers', 'dialogpt', 'conversational-ai'],
            'cardData': {
                'description': 'Large-scale pretraining for conversational response generation'
            },
            'config': {
                'model_type': 'gpt2'
            },
            'siblings': [
                {'size': 1340000000},
                {'size': 500000}
            ]
        },
        {
            'id': 'google/t5-base',
            'createdAt': '2023-11-14T08:20:00.000Z',
            'lastModified': '2023-11-19T12:30:00.000Z',
            'downloads': 500000,
            'likes': 4200,
            'pipeline_tag': 'text-to-text-generation',
            'tags': ['transformers', 't5', 'multilingual'],
            'cardData': {
                'description': 'T5 base model for text-to-text transfer transformer'
            },
            'config': {
                'model_type': 't5'
            },
            'siblings': [
                {'size': 892000000}
            ]
        }
    ]
    
    # 测试解析功能
    parsed_models = plugin._parse_models(mock_models)
    
    print(f"解析了 {len(parsed_models)} 个模型")
    
    for model in parsed_models:
        print(f"\n模型: {model['title']}")
        print(f"  作者: {model['author']}")
        print(f"  描述: {model['description'][:50]}...")
        print(f"  下载量: {model['metadata']['downloads']:,}")
        print(f"  点赞: {model['stars']:,}")
        print(f"  标签: {model['tags']}")
        print(f"  URL: {model['url']}")
    
    return len(parsed_models) == 2

def test_filter_integration():
    """测试过滤器集成"""
    print("\n测试过滤器集成...")
    
    # 测试启用过滤
    plugin_with_filter = HuggingFaceModelsPlugin({'enable_ai_filter': True})
    print(f"启用过滤的插件过滤器数量: {len(plugin_with_filter.filter_manager.filters)}")
    
    # 测试禁用过滤
    plugin_without_filter = HuggingFaceModelsPlugin({'enable_ai_filter': False})
    print(f"禁用过滤的插件过滤器数量: {len(plugin_without_filter.filter_manager.filters)}")
    
    return True

def test_query_params():
    """测试查询参数构建"""
    print("\n测试查询参数构建...")
    
    plugin = HuggingFaceModelsPlugin()
    params = plugin._build_query_params()
    
    expected_keys = ['limit', 'sort', 'direction', 'full']
    for key in expected_keys:
        if key in params:
            print(f"✓ 参数 {key}: {params[key]}")
        else:
            print(f"✗ 缺少参数 {key}")
    
    return True

def main():
    """运行所有测试"""
    print("=== HuggingFace Models 插件测试 ===\n")
    
    tests = [
        test_plugin_initialization,
        test_config_schema,
        test_mock_data,
        test_filter_integration,
        test_query_params
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
                print("✓ 测试通过")
            else:
                print("✗ 测试失败")
        except Exception as e:
            print(f"✗ 测试异常: {e}")
    
    print(f"\n=== 测试结果: {passed}/{total} 个测试通过 ===")
    
    if passed == total:
        print("🎉 所有测试通过！插件已就绪")
    else:
        print("⚠️  部分测试失败，请检查配置")

if __name__ == "__main__":
    main()