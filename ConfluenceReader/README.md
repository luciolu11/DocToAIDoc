# Confluence Reader

一个用于访问Confluence并将内容下载到本地的工具，便于使用大模型进行后续分析。

## 功能

- 连接Confluence API并认证
- 下载页面内容和附件
- 将内容转换为适合AI分析的格式
- 支持批量下载和增量更新
- 本地存储和管理下载的内容

## 安装

```bash
pip install -r requirements.txt
```

## 配置

1. 复制 `.env.example` 到 `.env`
2. 填写Confluence配置信息：
   - CONFLUENCE_URL: Confluence服务器地址
   - CONFLUENCE_USERNAME: 用户名
   - CONFLUENCE_API_TOKEN: API令牌或密码

## 使用

```bash
# 下载指定空间的所有内容
python confluence_reader.py --space KEY --output ./data

# 下载指定页面及其子页面
python confluence_reader.py --page-id 12345 --output ./data

# 增量更新（只下载新内容）
python confluence_reader.py --space KEY --output ./data --incremental
```

## 输出格式

下载的内容将保存为以下格式：
- JSON: 原始页面元数据和内容
- Markdown: 转换后的文本内容，便于AI分析
- Attachments: 原始附件文件