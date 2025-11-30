#!/usr/bin/env python3
"""
示例脚本 - 展示如何使用Confluence Reader
"""

import os
import sys
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from confluence_client import ConfluenceAPIClient
from content_processor import ContentProcessor
from config import ConfigManager

def example_basic_usage():
    """基本使用示例"""
    print("=== 基本使用示例 ===")
    
    # 加载配置
    config_manager = ConfigManager(".env")
    config = config_manager.load_config()
    
    # 创建API客户端
    client = ConfluenceAPIClient(
        base_url=config.confluence.url,
        username=config.confluence.username,
        api_token=config.confluence.api_token
    )
    
    # 获取所有空间
    spaces = client.get_spaces(limit=10)
    print(f"找到 {len(spaces)} 个空间:")
    for space in spaces:
        print(f"  - {space.key}: {space.name}")
    
    # 如果有空间，获取第一个空间的页面
    if spaces:
        space_key = spaces[0].key
        print(f"\n获取空间 {space_key} 的页面...")
        pages = client.get_space_pages(space_key, limit=5)
        print(f"找到 {len(pages)} 个页面")
        
        if pages:
            first_page = pages[0]
            print(f"第一个页面: {first_page.title} (ID: {first_page.id})")
            
            # 获取页面详情
            detailed_page = client.get_page_by_id(first_page.id)
            if detailed_page:
                print(f"页面内容长度: {len(detailed_page.content)} 字符")

def example_content_processing():
    """内容处理示例"""
    print("\n=== 内容处理示例 ===")
    
    # 创建内容处理器
    processor = ContentProcessor("./example_output")
    
    # 示例页面数据
    example_page = {
        'id': '12345',
        'title': '示例页面',
        'space_key': 'TEST',
        'content': '''
        <h1>欢迎使用Confluence</h1>
        <p>这是一个<strong>示例页面</strong>，用于展示内容处理功能。</p>
        <h2>功能特点</h2>
        <ul>
            <li>支持HTML到Markdown转换</li>
            <li>提取内容特征</li>
            <li>生成AI友好的格式</li>
        </ul>
        <table>
            <tr><th>功能</th><th>描述</th></tr>
            <tr><td>转换</td><td>HTML转Markdown</td></tr>
            <tr><td>分析</td><td>内容特征提取</td></tr>
        </table>
        ''',
        'version': 1,
        'created_date': '2024-01-01T00:00:00Z',
        'modified_date': '2024-01-01T00:00:00Z',
        'author': '测试用户',
        'parent_id': None,
        'attachments': []
    }
    
    # 处理页面
    result = processor.process_page(example_page)
    print(f"页面处理完成:")
    print(f"  - JSON文件: {result['json_file']}")
    print(f"  - Markdown文件: {result['markdown_file']}")
    print(f"  - 字数: {result['word_count']}")
    print(f"  - 内容哈希: {result['content_hash']}")

def example_ai_preparation():
    """AI分析准备示例"""
    print("\n=== AI分析准备示例 ===")
    
    # 这里需要先有下载的数据
    data_dir = "./confluence_data"
    if os.path.exists(data_dir):
        print(f"数据目录存在: {data_dir}")
        print("可以运行以下命令进行AI分析准备:")
        print(f"  python ai_preparation_tool.py dataset --data-dir {data_dir}")
        print(f"  python ai_preparation_tool.py knowledge-base --data-dir {data_dir}")
        print(f"  python ai_preparation_tool.py summary --data-dir {data_dir}")
        print(f"  python ai_preparation_tool.py all --data-dir {data_dir}")
    else:
        print(f"数据目录不存在: {data_dir}")
        print("请先使用confluence_reader.py下载数据")

def example_command_line_usage():
    """命令行使用示例"""
    print("\n=== 命令行使用示例 ===")
    
    examples = [
        {
            "desc": "下载整个空间",
            "cmd": "python confluence_reader.py --space KEY --output ./data"
        },
        {
            "desc": "下载页面树",
            "cmd": "python confluence_reader.py --page-id 12345 --output ./data"
        },
        {
            "desc": "搜索并下载",
            "cmd": "python confluence_reader.py --cql 'space = DEV AND title ~ \"API\"' --output ./data"
        },
        {
            "desc": "增量更新",
            "cmd": "python confluence_reader.py --space KEY --output ./data --incremental"
        },
        {
            "desc": "指定工作线程数",
            "cmd": "python confluence_reader.py --space KEY --output ./data --workers 10"
        },
        {
            "desc": "详细日志",
            "cmd": "python confluence_reader.py --space KEY --output ./data --verbose"
        }
    ]
    
    for example in examples:
        print(f"\n{example['desc']}:")
        print(f"  {example['cmd']}")

def check_environment():
    """检查环境配置"""
    print("\n=== 环境检查 ===")
    
    # 检查配置文件
    env_file = ".env"
    if os.path.exists(env_file):
        print(f"✓ 配置文件存在: {env_file}")
        
        # 检查必要的环境变量
        from dotenv import load_dotenv
        load_dotenv(env_file)
        
        required_vars = [
            'CONFLUENCE_URL',
            'CONFLUENCE_USERNAME', 
            'CONFLUENCE_API_TOKEN'
        ]
        
        for var in required_vars:
            value = os.getenv(var)
            if value:
                print(f"✓ {var}: 已设置")
            else:
                print(f"✗ {var}: 未设置")
    else:
        print(f"✗ 配置文件不存在: {env_file}")
        print("  请复制 .env.example 到 .env 并填写配置信息")
    
    # 检查依赖包
    try:
        import requests
        import pandas
        import bs4
        import markdown
        import click
        import tqdm
        print("✓ 所有依赖包已安装")
    except ImportError as e:
        print(f"✗ 缺少依赖包: {e}")
        print("  请运行: pip install -r requirements.txt")

def main():
    """主函数"""
    print("Confluence Reader 示例脚本")
    print("=" * 50)
    
    try:
        # 检查环境
        check_environment()
        
        # 运行示例
        example_basic_usage()
        example_content_processing()
        example_ai_preparation()
        example_command_line_usage()
        
        print("\n" + "=" * 50)
        print("示例脚本执行完成！")
        print("\n下一步:")
        print("1. 配置 .env 文件中的Confluence连接信息")
        print("2. 运行: python confluence_reader.py --help 查看帮助")
        print("3. 使用命令行工具下载Confluence内容")
        print("4. 使用AI准备工具处理下载的内容")
        
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()