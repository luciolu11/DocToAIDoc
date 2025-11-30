# 🚀 快速开始指南

## 第一步：安装和配置

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 运行设置向导
```bash
python setup.py
```

### 3. 配置Confluence连接
编辑 `.env` 文件，填写你的Confluence信息：
```env
CONFLUENCE_URL=https://your-domain.atlassian.net/wiki
CONFLUENCE_USERNAME=your-email@example.com
CONFLUENCE_API_TOKEN=your-api-token
```

## 第二步：获取API令牌

1. 登录你的Confluence
2. 点击右上角头像 → **管理账户**
3. 选择 **安全** 标签页
4. 点击 **创建和管理API令牌**
5. 创建新令牌并保存好

## 第三步：开始下载

### 下载整个空间
```bash
python confluence_reader.py --space KEY --output ./data
```

### 下载指定页面及其子页面
```bash
python confluence_reader.py --page-id 12345 --output ./data
```

### 搜索特定内容
```bash
python confluence_reader.py --cql 'space = DEV AND title ~ "API"' --output ./data
```

## 第四步：AI分析准备

下载完成后，准备数据用于AI分析：

```bash
# 创建结构化数据集
python ai_preparation_tool.py dataset --data-dir ./data

# 创建知识库
python ai_preparation_tool.py knowledge-base --data-dir ./data

# 生成内容摘要
python ai_preparation_tool.py summary --data-dir ./data

# 一键完成所有准备
python ai_preparation_tool.py all --data-dir ./data
```

## 📊 输出文件说明

下载完成后，你会得到：

- **`confluence_dataset.csv`** - 结构化数据集，适合机器学习
- **`knowledge_base/`** - 按空间组织的知识库文件
- **`content_summary.json`** - 内容统计和分析报告
- **`metadata.json`** - 页面元数据索引

## 🔍 常用CQL查询示例

```bash
# 下载最近更新的页面
python confluence_reader.py --cql 'modified >= "2024-01-01"' --output ./data

# 下载包含特定关键词的页面
python confluence_reader.py --cql 'text ~ "人工智能"' --output ./data

# 下载特定类型的内容
python confluence_reader.py --cql 'type = page AND space = DOC' --output ./data
```

## ⚡ 性能优化技巧

1. **增量更新**：使用 `--incremental` 只下载新内容
2. **调整线程数**：根据网络情况设置 `--workers` 参数
3. **分批处理**：大量内容建议分批下载
4. **过滤空间**：使用 `INCLUDE_SPACES` 或 `EXCLUDE_SPACES`

## 🆘 遇到问题？

1. **认证失败**：检查API令牌和用户名
2. **权限错误**：确认有访问目标空间的权限
3. **下载中断**：使用增量更新继续下载
4. **查看日志**：检查 `confluence_reader.log` 文件

## 📚 下一步

- 查看完整的 [DOCUMENTATION.md](DOCUMENTATION.md)
- 运行 `python confluence_reader.py --help` 查看所有选项
- 尝试不同的CQL查询组合
- 探索AI分析工具的功能

---

**准备好开始了吗？** 🎯

```bash
python setup.py
```