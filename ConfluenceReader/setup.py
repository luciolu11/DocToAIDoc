#!/usr/bin/env python3
"""
设置脚本 - 帮助用户快速配置和使用Confluence Reader
"""

import os
import sys
import json
from pathlib import Path

def create_env_file():
    """创建.env配置文件"""
    env_content = """# Confluence API配置
CONFLUENCE_URL=https://your-domain.atlassian.net/wiki
CONFLUENCE_USERNAME=your-email@example.com
CONFLUENCE_API_TOKEN=your-api-token

# 下载配置
DOWNLOAD_PATH=./confluence_data
MAX_WORKERS=5
RATE_LIMIT_DELAY=0.5

# 输出格式
SAVE_JSON=true
SAVE_MARKDOWN=true
SAVE_HTML=false
INCLUDE_ATTACHMENTS=true

# 过滤配置
EXCLUDE_SPACES=
INCLUDE_SPACES=
MAX_DEPTH=10"""

    env_file = ".env"
    if os.path.exists(env_file):
        print(f"配置文件 {env_file} 已存在")
        response = input("是否覆盖现有配置文件? (y/N): ")
        if response.lower() != 'y':
            return False
    
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print(f"✓ 配置文件 {env_file} 已创建")
    return True

def create_config_json():
    """创建JSON配置文件"""
    config = {
        "confluence": {
            "url": "https://your-domain.atlassian.net/wiki",
            "username": "your-email@example.com",
            "api_token": "your-api-token"
        },
        "download": {
            "path": "./confluence_data",
            "max_workers": 5,
            "rate_limit_delay": 0.5,
            "incremental": True
        },
        "output": {
            "save_json": True,
            "save_markdown": True,
            "save_html": False,
            "include_attachments": True
        },
        "filter": {
            "exclude_spaces": [],
            "include_spaces": [],
            "max_depth": 10
        }
    }
    
    config_file = "config.json"
    if os.path.exists(config_file):
        print(f"配置文件 {config_file} 已存在")
        response = input("是否覆盖现有配置文件? (y/N): ")
        if response.lower() != 'y':
            return False
    
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 配置文件 {config_file} 已创建")
    return True

def show_usage_examples():
    """显示使用示例"""
    examples = [
        ("基本用法 - 下载整个空间", "python confluence_reader.py --space KEY --output ./data"),
        ("下载页面树", "python confluence_reader.py --page-id 12345 --output ./data"),
        ("搜索并下载", "python confluence_reader.py --cql 'space = DEV AND title ~ \"API\"' --output ./data"),
        ("增量更新", "python confluence_reader.py --space KEY --output ./data --incremental"),
        ("指定工作线程", "python confluence_reader.py --space KEY --output ./data --workers 10"),
        ("详细日志", "python confluence_reader.py --space KEY --output ./data --verbose"),
        ("", ""),
        ("AI分析准备 - 创建数据集", "python ai_preparation_tool.py dataset"),
        ("AI分析准备 - 创建知识库", "python ai_preparation_tool.py knowledge-base"),
        ("AI分析准备 - 创建摘要报告", "python ai_preparation_tool.py summary"),
        ("AI分析准备 - 全部执行", "python ai_preparation_tool.py all"),
    ]
    
    print("\n" + "="*60)
    print("使用示例")
    print("="*60)
    
    for desc, cmd in examples:
        if desc and cmd:
            print(f"\n{desc}:")
            print(f"  {cmd}")
        else:
            print()

def show_configuration_help():
    """显示配置帮助"""
    print("\n" + "="*60)
    print("配置说明")
    print("="*60)
    
    print("""
1. 获取Confluence API信息:
   - 登录Confluence
   - 进入个人设置 → 安全 → API令牌
   - 创建新的API令牌
   - 记录: 服务器URL、用户名、API令牌

2. 配置选项说明:
   - CONFLUENCE_URL: Confluence服务器地址
   - CONFLUENCE_USERNAME: 登录邮箱或用户名  
   - CONFLUENCE_API_TOKEN: API令牌
   - DOWNLOAD_PATH: 下载内容保存路径
   - MAX_WORKERS: 并发下载线程数
   - RATE_LIMIT_DELAY: 请求间隔时间(秒)
   - INCREMENTAL: 是否增量更新
   - INCLUDE_ATTACHMENTS: 是否下载附件
   - MAX_DEPTH: 页面树最大深度

3. 常用CQL查询示例:
   - space = KEY: 指定空间
   - title ~ "关键词": 标题包含关键词
   - created >= "2024-01-01": 指定日期后创建
   - type = page: 只搜索页面
   - AND、OR、NOT: 逻辑组合
""")

def main():
    """主函数"""
    print("Confluence Reader 设置工具")
    print("="*60)
    
    while True:
        print("\n选项:")
        print("1. 创建.env配置文件")
        print("2. 创建JSON配置文件")
        print("3. 显示使用示例")
        print("4. 显示配置帮助")
        print("5. 退出")
        
        choice = input("\n请选择 (1-5): ").strip()
        
        if choice == '1':
            create_env_file()
        elif choice == '2':
            create_config_json()
        elif choice == '3':
            show_usage_examples()
        elif choice == '4':
            show_configuration_help()
        elif choice == '5':
            print("\n感谢使用 Confluence Reader!")
            print("\n下一步:")
            print("1. 编辑配置文件，填写Confluence连接信息")
            print("2. 运行: python confluence_reader.py --help 查看帮助")
            print("3. 开始下载Confluence内容")
            break
        else:
            print("无效选择，请重新输入")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n用户中断，退出程序")
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()