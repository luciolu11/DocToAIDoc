# Confluence Reader - AI分析工具

一个功能强大的Python工具，用于从Confluence下载内容并将其转换为适合AI分析的格式。

## 🚀 功能特性

### 核心功能
- **API集成**: 完整的Confluence REST API客户端
- **内容下载**: 支持空间、页面树、搜索结果的批量下载
- **格式转换**: HTML转Markdown，便于AI处理
- **附件管理**: 自动下载和管理页面附件
- **增量更新**: 只下载更新的内容，节省时间和带宽
- **并发处理**: 多线程并发下载，提高效率

### AI分析准备
- **数据集创建**: 生成结构化的CSV数据集
- **知识库构建**: 按空间和主题组织内容
- **内容摘要**: 生成详细的内容分析报告
- **特征提取**: 自动提取代码、表格、链接等特征

## 📋 安装要求

### 系统要求
- Python 3.7+
- Windows/Linux/macOS

### 依赖包
```bash
pip install -r requirements.txt
```

## 🔧 快速开始

### 1. 安装和配置
```bash
# 克隆或下载项目
cd ConfluenceReader

# 安装依赖
pip install -r requirements.txt

# 运行设置向导
python setup.py
```

### 2. 配置Confluence连接
编辑 `.env` 文件：
```env
CONFLUENCE_URL=https://your-domain.atlassian.net/wiki
CONFLUENCE_USERNAME=your-email@example.com
CONFLUENCE_API_TOKEN=your-api-token
```

### 3. 获取API令牌
1. 登录Confluence
2. 点击头像 → 管理账户
3. 安全 → 创建和管理API令牌
4. 创建新令牌并保存

## 📖 使用指南

### 基本命令

#### 下载整个空间
```bash
python confluence_reader.py --space KEY --output ./data
```

#### 下载页面树
```bash
python confluence_reader.py --page-id 12345 --output ./data
```

#### 搜索并下载
```bash
python confluence_reader.py --cql 'space = DEV AND title ~ "API"' --output ./data
```

#### 增量更新
```bash
python confluence_reader.py --space KEY --output ./data --incremental
```

### 高级选项

```bash
# 指定工作线程数
python confluence_reader.py --space KEY --output ./data --workers 10

# 详细日志
python confluence_reader.py --space KEY --output ./data --verbose

# 限制页面树深度
python confluence_reader.py --page-id 12345 --output ./data --max-depth 5
```

### AI分析准备

下载完成后，使用AI准备工具处理数据：

```bash
# 创建数据集
python ai_preparation_tool.py dataset --data-dir ./data

# 创建知识库
python ai_preparation_tool.py knowledge-base --data-dir ./data

# 创建摘要报告
python ai_preparation_tool.py summary --data-dir ./data

# 执行所有步骤
python ai_preparation_tool.py all --data-dir ./data
```

## 📊 输出格式

### 目录结构
```
confluence_data/
├── json/                    # 原始JSON数据
│   └── page_12345.json
├── markdown/                # Markdown格式内容
│   └── 12345_页面标题.md
├── attachments/             # 附件文件
│   └── 12345/
│       └── file.pdf
└── metadata.json           # 元数据索引
```

### AI分析文件
```
confluence_data/
├── confluence_dataset.csv   # 结构化数据集
├── knowledge_base/          # 知识库文件
│   └── SPACE_knowledge_base.json
└── content_summary.json     # 内容摘要报告
```

## 🔍 CQL查询语法

### 基本查询
```
space = KEY                    # 指定空间
title ~ "关键词"                # 标题包含关键词
text ~ "内容关键词"             # 内容包含关键词
type = page                    # 只搜索页面
created >= "2024-01-01"        # 创建日期
modified >= "2024-01-01"       # 修改日期
```

### 组合查询
```
space = DEV AND title ~ "API"
space = DOC AND created >= "2024-01-01"
title ~ "用户" OR text ~ "用户"
space = TEST AND type = page AND modified >= "2024-01-01"
```

## ⚙️ 配置选项

### 基本配置
```env
# Confluence连接
CONFLUENCE_URL=https://your-domain.atlassian.net/wiki
CONFLUENCE_USERNAME=your-email@example.com
CONFLUENCE_API_TOKEN=your-api-token

# 下载设置
DOWNLOAD_PATH=./confluence_data
MAX_WORKERS=5
RATE_LIMIT_DELAY=0.5
```

### 输出格式
```env
# 输出选项
SAVE_JSON=true
SAVE_MARKDOWN=true
SAVE_HTML=false
INCLUDE_ATTACHMENTS=true
```

### 过滤选项
```env
# 空间过滤
EXCLUDE_SPACES=PERSONAL,TRASH
INCLUDE_SPACES=DEV,DOC,PROD

# 深度限制
MAX_DEPTH=10
```

## 🛠️ 故障排除

### 常见问题

#### 认证失败
- 检查API令牌是否正确
- 确认用户名格式（邮箱或用户名）
- 验证Confluence URL格式

#### 权限错误
- 确认有访问目标空间的权限
- 检查API令牌权限范围
- 验证Confluence实例设置

#### 下载中断
- 使用增量更新继续下载
- 检查网络连接稳定性
- 调整工作线程数

### 日志调试
```bash
# 启用详细日志
python confluence_reader.py --space KEY --output ./data --verbose

# 查看日志文件
cat confluence_reader.log
```

## 🔧 扩展开发

### 自定义内容处理
```python
from content_processor import ContentProcessor

class MyContentProcessor(ContentProcessor):
    def _convert_to_markdown(self, page_data):
        # 自定义转换逻辑
        markdown_content = super()._convert_to_markdown(page_data)
        # 添加自定义处理
        return self.custom_processing(markdown_content)
```

### 自定义API客户端
```python
from confluence_client import ConfluenceAPIClient

class MyAPIClient(ConfluenceAPIClient):
    def _make_request(self, method, endpoint, params=None, data=None):
        # 自定义请求逻辑
        return super()._make_request(method, endpoint, params, data)
```

## 📈 性能优化

### 并发设置
- `MAX_WORKERS`: 根据网络带宽调整
- `RATE_LIMIT_DELAY`: 避免API限流

### 内存管理
- 使用增量更新处理大量数据
- 定期清理临时文件
- 监控内存使用情况

### 网络优化
- 使用稳定网络连接
- 配置适当的超时时间
- 启用压缩传输

## 🔒 安全考虑

### API安全
- 保护API令牌，不要提交到代码仓库
- 使用环境变量存储敏感信息
- 定期轮换API令牌

### 数据安全
- 加密存储敏感内容
- 控制下载数据的访问权限
- 定期备份重要数据

## 📚 相关资源

### Confluence API文档
- [Confluence Cloud REST API](https://developer.atlassian.com/cloud/confluence/rest/)
- [CQL查询语法](https://developer.atlassian.com/cloud/confluence/advanced-searching-using-cql/)

### Python库文档
- [Requests](https://docs.python-requests.org/)
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Pandas](https://pandas.pydata.org/docs/)

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个项目。

### 开发环境设置
```bash
# 克隆项目
git clone <repository-url>
cd ConfluenceReader

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -r requirements.txt
```

## 📄 许可证

MIT License - 详见LICENSE文件

## 🆘 支持

如有问题，请：
1. 查看本README文档
2. 检查日志文件
3. 提交Issue到项目仓库

---

**Happy Confluence Reading!** 📖✨