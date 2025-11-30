# 智能文档生成器 - 使用指南

## 🚀 功能概述

智能文档生成器能够基于现有的Confluence内容，自动生成高质量的技术文档。主要功能包括：

- **内容分析**: 智能分析现有文档的质量和结构
- **文档生成**: 基于模板自动生成各类技术文档
- **质量验证**: 多维度验证生成内容的质量
- **格式转换**: 支持Markdown、HTML、Confluence格式
- **批量处理**: 支持批量生成和发布文档

## 📋 支持的文档类型

### 1. 技术指南 (technical_guide)
- 开发指南
- 架构说明
- 技术规范

### 2. API文档 (api_documentation)
- API接口文档
- 使用说明
- 错误码说明

### 3. 用户手册 (user_manual)
- 产品使用指南
- 操作手册
- 快速入门

### 4. 故障排除 (troubleshooting)
- 常见问题解答
- 错误解决方案
- 故障诊断指南

### 5. 最佳实践 (best_practices)
- 编码规范
- 设计原则
- 实施建议

## 🎯 快速开始

### 1. 分析现有内容

```bash
# 分析整个空间的内容质量
python docgen.py analyze --source-type space --source-param space_key=DEV

# 分析特定页面树
python docgen.py analyze --source-type page_tree --source-param page_id=12345 --source-param max_depth=3

# 基于搜索条件分析
python docgen.py analyze --source-type search --source-param "cql=space = DEV AND title ~ API"
```

### 2. 生成新文档

#### 交互式模式
```bash
python docgen.py generate --source-type space --source-param space_key=DEV
```

#### 使用生成计划文件
```bash
# 创建生成计划文件
cat > generation_plan.json << EOF
[
  {
    "document_type": "api_documentation",
    "title": "用户管理API完整文档",
    "space_key": "DEV",
    "filter_criteria": {
      "keywords": ["用户", "API", "认证"]
    }
  },
  {
    "document_type": "best_practices",
    "title": "微服务架构最佳实践",
    "space_key": "ARCH",
    "filter_criteria": {
      "keywords": ["微服务", "架构"]
    }
  }
]
EOF

# 执行生成
python docgen.py generate --source-type space --source-param space_key=DEV --generation-plan generation_plan.json
```

### 3. 发布到Confluence

```bash
# 生成并发布文档
python docgen.py generate \
  --source-type space \
  --source-param space_key=DEV \
  --space-key TARGET_SPACE \
  --parent-page-id 12345 \
  --publish \
  --create-hierarchy
```

## 🔧 高级功能

### 内容质量分析

生成器会自动分析源内容的质量，包括：

- **可读性评分**: 基于句子长度、词汇复杂度等
- **技术深度**: 技术术语密度和准确性
- **结构完整性**: 标题层次、段落组织
- **内容一致性**: 术语使用、格式规范

### 智能内容优化

自动优化生成内容：

- **语法修正**: 修正拼写和语法错误
- **风格统一**: 统一术语和表达方式
- **结构优化**: 改善文档组织结构
- **内容补充**: 根据上下文补充缺失信息

### 质量验证控制

多维度验证生成内容：

```python
from content_validator import ContentValidator, ValidationLevel

validator = ContentValidator(validation_level=ValidationLevel.STRICT)
result = validator.validate_content(
    title="API开发指南",
    content=generated_content,
    document_type="technical_guide"
)

print(f"质量评分: {result.overall_score}/100")
print(f"验证结果: {'通过' if result.is_valid else '需要改进'}")
```

## 📊 生成文档结构

生成的文档通常包含以下结构：

```markdown
# 文档标题

## 文档信息
- 类型：技术指南/API文档/用户手册
- 生成时间：2024-01-30 10:00:00
- 质量评分：8.5/10

---

## 主要内容
1. 概述/介绍
2. 前置条件/环境要求
3. 详细步骤/使用指南
4. 代码示例/实际案例
5. 常见问题/故障排除
6. 参考资料/相关链接

---

*本文档由Confluence文档生成器自动生成*
*最后更新：2024-01-30 10:00:00*
```

## 🎨 自定义模板

### 创建自定义模板

```python
from document_generator import ConfluenceDocumentGenerator, DocumentType, ContentTemplate

generator = ConfluenceDocumentGenerator()

# 添加自定义模板
custom_template = ContentTemplate(
    name="项目文档模板",
    document_type=DocumentType.TECHNICAL_GUIDE,
    structure={
        "project_overview": "项目概述",
        "requirements": "需求说明",
        "architecture": "架构设计",
        "implementation": "实现细节",
        "testing": "测试方案",
        "deployment": "部署指南"
    },
    required_sections=["project_overview", "requirements"],
    optional_sections=["testing", "deployment"],
    style_guidelines={
        "tone": "professional",
        "complexity": "advanced",
        "format": "structured"
    }
)

generator.templates["custom_project"] = custom_template
```

### 使用自定义模板生成

```python
document = generator.generate_document(
    source_content=existing_docs,
    document_type="custom_project",
    title="新项目开发文档",
    space_key="PROJECTS"
)
```

## 🔍 内容分析示例

### 分析结果解读

```json
{
  "overall_score": 75.5,
  "quality_level": "good",
  "metrics": {
    "word_count": 1500,
    "readability_score": 0.82,
    "technical_term_density": 0.15,
    "heading_count": 8,
    "code_block_count": 3
  },
  "issues": [
    {
      "type": "unclear_expression",
      "description": "发现模糊表达：'可能'",
      "severity": 2,
      "suggestion": "使用更具体的表达方式"
    }
  ],
  "strengths": [
    "内容可读性良好",
    "包含实用的代码示例",
    "结构清晰"
  ]
}
```

## 📈 质量评估标准

### 评分等级
- **优秀 (90-100分)**: 内容完整、准确、易读
- **良好 (70-89分)**: 内容质量较好，有少量改进空间
- **一般 (50-69分)**: 内容基本可用，需要优化
- **较差 (30-49分)**: 内容存在明显问题
- **不可接受 (0-29分)**: 内容需要重写

### 验证维度

1. **语法准确性**: 拼写、语法、格式正确性
2. **语义清晰度**: 表达明确、逻辑一致
3. **技术准确性**: 术语使用、代码示例正确性
4. **内容完整性**: 必要信息的覆盖程度
5. **风格一致性**: 术语、格式统一性
6. **原创性**: 避免重复和模板化内容

## 🚀 最佳实践建议

### 1. 内容准备
- 确保源内容质量良好
- 统一术语和表达方式
- 提供足够的上下文信息

### 2. 生成策略
- 按主题分批生成文档
- 先生成大纲，再细化内容
- 使用适当的过滤条件

### 3. 质量控制
- 启用严格的质量验证
- 人工审核关键文档
- 定期更新和优化

### 4. 发布管理
- 使用版本控制
- 创建清晰的文档结构
- 添加适当的标签和元数据

## 🔧 故障排除

### 常见问题

**Q: 生成的文档质量不高怎么办？**
A: 检查源内容质量，调整生成参数，使用更严格的验证级别。

**Q: 文档格式不符合要求怎么办？**
A: 自定义模板，调整格式转换规则，后处理格式化。

**Q: 批量生成失败怎么办？**
A: 检查网络连接，验证API权限，分批处理大量文档。

### 性能优化

- 使用增量更新避免重复处理
- 合理设置并发参数
- 缓存分析结果提高效率

## 📚 相关模块

- `document_generator.py`: 核心文档生成器
- `content_analyzer.py`: 内容分析器
- `content_validator.py`: 质量验证器
- `confluence_publisher.py`: Confluence发布器
- `docgen.py`: 命令行界面

---

**开始使用**: `python docgen.py --help`