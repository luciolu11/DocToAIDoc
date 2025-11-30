#!/usr/bin/env python3
"""
Confluence文档生成器 - 基于现有内容生成新文档
"""

import json
import re
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class DocumentType(Enum):
    """文档类型枚举"""
    TECHNICAL_GUIDE = "technical_guide"
    API_DOCUMENTATION = "api_documentation"
    USER_MANUAL = "user_manual"
    TROUBLESHOOTING = "troubleshooting"
    BEST_PRACTICES = "best_practices"
    MEETING_NOTES = "meeting_notes"
    PROJECT_PLAN = "project_plan"
    KNOWLEDGE_BASE = "knowledge_base"

class ContentQuality(Enum):
    """内容质量等级"""
    DRAFT = "draft"
    REVIEWED = "reviewed"
    FINAL = "final"
    PUBLISHED = "published"

@dataclass
class GeneratedDocument:
    """生成的文档数据结构"""
    title: str
    content: str
    document_type: DocumentType
    space_key: str
    parent_id: Optional[str] = None
    tags: List[str] = None
    references: List[str] = None
    generated_at: datetime = None
    quality_score: float = 0.0
    source_pages: List[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.references is None:
            self.references = []
        if self.generated_at is None:
            self.generated_at = datetime.now()
        if self.source_pages is None:
            self.source_pages = []
        if self.metadata is None:
            self.metadata = {}

@dataclass
class ContentTemplate:
    """内容模板"""
    name: str
    document_type: DocumentType
    structure: Dict[str, Any]
    required_sections: List[str]
    optional_sections: List[str]
    style_guidelines: Dict[str, str]

class ConfluenceDocumentGenerator:
    """Confluence文档生成器"""
    
    def __init__(self, output_dir: str = "./generated_docs"):
        self.output_dir = Path(output_dir)
        self.templates_dir = self.output_dir / "templates"
        self.generated_dir = self.output_dir / "generated"
        self.reports_dir = self.output_dir / "reports"
        
        # 创建目录
        for dir_path in [self.templates_dir, self.generated_dir, self.reports_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # 初始化模板
        self._initialize_templates()
    
    def _initialize_templates(self):
        """初始化文档模板"""
        self.templates = {
            DocumentType.TECHNICAL_GUIDE: ContentTemplate(
                name="技术指南模板",
                document_type=DocumentType.TECHNICAL_GUIDE,
                structure={
                    "overview": "概述和目标",
                    "prerequisites": "前置条件",
                    "step_by_step": "详细步骤",
                    "examples": "代码示例",
                    "troubleshooting": "常见问题",
                    "references": "参考资料"
                },
                required_sections=["overview", "step_by_step"],
                optional_sections=["prerequisites", "examples", "troubleshooting"],
                style_guidelines={
                    "tone": "professional",
                    "complexity": "intermediate",
                    "format": "structured"
                }
            ),
            DocumentType.API_DOCUMENTATION: ContentTemplate(
                name="API文档模板",
                document_type=DocumentType.API_DOCUMENTATION,
                structure={
                    "overview": "API概述",
                    "authentication": "认证方式",
                    "endpoints": "接口端点",
                    "request_format": "请求格式",
                    "response_format": "响应格式",
                    "error_codes": "错误码",
                    "examples": "使用示例",
                    "rate_limits": "限流规则"
                },
                required_sections=["overview", "endpoints", "examples"],
                optional_sections=["rate_limits", "error_codes"],
                style_guidelines={
                    "tone": "technical",
                    "complexity": "advanced",
                    "format": "api_reference"
                }
            ),
            DocumentType.USER_MANUAL: ContentTemplate(
                name="用户手册模板",
                document_type=DocumentType.USER_MANUAL,
                structure={
                    "introduction": "产品介绍",
                    "getting_started": "快速开始",
                    "features": "功能说明",
                    "usage_guide": "使用指南",
                    "faq": "常见问题",
                    "support": "技术支持"
                },
                required_sections=["introduction", "usage_guide"],
                optional_sections=["faq", "support"],
                style_guidelines={
                    "tone": "friendly",
                    "complexity": "beginner",
                    "format": "user_friendly"
                }
            ),
            DocumentType.TROUBLESHOOTING: ContentTemplate(
                name="故障排除模板",
                document_type=DocumentType.TROUBLESHOOTING,
                structure={
                    "symptoms": "问题症状",
                    "causes": "可能原因",
                    "solutions": "解决方案",
                    "prevention": "预防措施",
                    "related_issues": "相关问题"
                },
                required_sections=["symptoms", "solutions"],
                optional_sections=["prevention", "related_issues"],
                style_guidelines={
                    "tone": "helpful",
                    "complexity": "intermediate",
                    "format": "problem_solution"
                }
            ),
            DocumentType.BEST_PRACTICES: ContentTemplate(
                name="最佳实践模板",
                document_type=DocumentType.BEST_PRACTICES,
                structure={
                    "introduction": "实践背景",
                    "principles": "核心原则",
                    "guidelines": "具体指导",
                    "examples": "实际案例",
                    "checklist": "检查清单",
                    "resources": "参考资源"
                },
                required_sections=["principles", "guidelines"],
                optional_sections=["examples", "checklist"],
                style_guidelines={
                    "tone": "authoritative",
                    "complexity": "intermediate",
                    "format": "guidelines"
                }
            )
        }
    
    def analyze_existing_content(self, content_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析现有内容，提取生成新文档所需的信息"""
        analysis = {
            "topics": {},
            "keywords": {},
            "patterns": {},
            "gaps": [],
            "opportunities": [],
            "content_quality": {},
            "recommendations": []
        }
        
        # 主题分析
        for content in content_data:
            title = content.get('title', '')
            text_content = self._extract_text_from_content(content.get('content', ''))
            
            # 提取关键词和主题
            topics = self._extract_topics(title, text_content)
            keywords = self._extract_keywords(text_content)
            
            for topic in topics:
                analysis["topics"][topic] = analysis["topics"].get(topic, 0) + 1
            
            for keyword, count in keywords.items():
                analysis["keywords"][keyword] = analysis["keywords"].get(keyword, 0) + count
            
            # 内容质量评估
            quality_score = self._assess_content_quality(text_content)
            analysis["content_quality"][content.get('id', '')] = quality_score
        
        # 识别内容空白和机会
        analysis["gaps"] = self._identify_content_gaps(analysis["topics"], analysis["keywords"])
        analysis["opportunities"] = self._identify_generation_opportunities(analysis)
        analysis["recommendations"] = self._generate_recommendations(analysis)
        
        return analysis
    
    def _extract_text_from_content(self, content: str) -> str:
        """从HTML或Markdown内容中提取纯文本"""
        # 简单的HTML标签移除
        text = re.sub(r'<[^>]+>', '', content)
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _extract_topics(self, title: str, content: str) -> List[str]:
        """提取主题"""
        # 简单的主题提取逻辑（可以扩展为更复杂的NLP处理）
        topics = []
        
        # 从标题中提取关键词
        title_words = re.findall(r'\b[A-Z][a-z]+\b', title)
        topics.extend(title_words)
        
        # 从内容中提取高频技术术语
        tech_terms = re.findall(r'\b(?:API|数据库|系统|架构|算法|接口|模块|服务)\b', content, re.IGNORECASE)
        topics.extend(tech_terms)
        
        return list(set(topics))  # 去重
    
    def _extract_keywords(self, text: str) -> Dict[str, int]:
        """提取关键词及其频率"""
        # 简单的关键词提取
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        keyword_counts = {}
        
        for word in words:
            if len(word) > 3 and word not in ['this', 'that', 'with', 'from', 'they', 'know', 'want', 'been', 'good', 'much', 'some', 'time', 'very', 'when', 'come', 'here', 'just', 'like', 'long', 'make', 'many', 'over', 'such', 'take', 'than', 'them', 'well', 'were', 'will', 'would']:
                keyword_counts[word] = keyword_counts.get(word, 0) + 1
        
        return dict(sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:20])
    
    def _assess_content_quality(self, text: str) -> float:
        """评估内容质量"""
        if not text:
            return 0.0
        
        score = 0.0
        
        # 长度评分
        word_count = len(text.split())
        if word_count > 100:
            score += 0.3
        elif word_count > 50:
            score += 0.2
        
        # 结构评分（检查标题、列表等）
        if re.search(r'#{1,6}\s+', text):
            score += 0.2
        
        if re.search(r'[-*+]\s+', text):
            score += 0.2
        
        # 技术深度评分
        tech_indicators = ['API', '代码', '函数', '类', '数据库', '算法', '架构']
        tech_count = sum(1 for indicator in tech_indicators if indicator.lower() in text.lower())
        score += min(tech_count * 0.1, 0.3)
        
        return min(score, 1.0)
    
    def _identify_content_gaps(self, topics: Dict[str, int], keywords: Dict[str, int]) -> List[str]:
        """识别内容空白"""
        gaps = []
        
        # 检查常见的文档类型是否缺失
        common_doc_types = ['API文档', '用户手册', '故障排除', '最佳实践', '架构设计']
        current_topics = set(topic.lower() for topic in topics.keys())
        
        for doc_type in common_doc_types:
            if not any(doc_type in topic for topic in current_topics):
                gaps.append(f"缺少{doc_type}相关内容")
        
        # 检查技术关键词覆盖
        essential_tech_keywords = ['安全', '性能', '测试', '部署', '监控']
        current_keywords = set(keywords.keys())
        
        for keyword in essential_tech_keywords:
            if not any(keyword in kw for kw in current_keywords):
                gaps.append(f"缺少{keyword}相关内容")
        
        return gaps
    
    def _identify_generation_opportunities(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """识别文档生成机会"""
        opportunities = []
        
        # 基于热门主题生成文档
        top_topics = sorted(analysis["topics"].items(), key=lambda x: x[1], reverse=True)[:5]
        
        for topic, count in top_topics:
            if count > 3:  # 出现频率高的主题
                opportunities.append({
                    "type": "topic_expansion",
                    "topic": topic,
                    "priority": "high",
                    "suggested_documents": [
                        f"{topic}最佳实践",
                        f"{topic}故障排除指南",
                        f"{topic}架构设计"
                    ]
                })
        
        # 基于内容空白生成文档
        gaps = analysis.get("gaps", [])
        for gap in gaps:
            opportunities.append({
                "type": "gap_filling",
                "description": gap,
                "priority": "medium"
            })
        
        return opportunities
    
    def _generate_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        # 基于内容质量评分
        quality_scores = analysis.get("content_quality", {}).values()
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        if avg_quality < 0.5:
            recommendations.append("建议提升现有文档的内容质量和深度")
        
        # 基于主题覆盖
        if len(analysis.get("topics", {})) < 10:
            recommendations.append("建议扩展更多技术主题，丰富知识库内容")
        
        # 基于关键词
        if len(analysis.get("keywords", {})) < 50:
            recommendations.append("建议增加更多技术细节和实现说明")
        
        return recommendations
    
    def generate_document(self, 
                         source_content: List[Dict[str, Any]],
                         document_type: DocumentType,
                         title: str,
                         space_key: str,
                         **kwargs) -> GeneratedDocument:
        """生成新文档"""
        
        # 获取模板
        template = self.templates.get(document_type)
        if not template:
            raise ValueError(f"不支持的文档类型: {document_type}")
        
        # 分析源内容
        content_analysis = self.analyze_existing_content(source_content)
        
        # 生成文档内容
        document_content = self._generate_content_from_template(
            template, source_content, content_analysis, title, **kwargs
        )
        
        # 生成文档元数据
        generated_doc = GeneratedDocument(
            title=title,
            content=document_content,
            document_type=document_type,
            space_key=space_key,
            parent_id=kwargs.get('parent_id'),
            tags=kwargs.get('tags', []),
            references=kwargs.get('references', []),
            source_pages=[content.get('id', '') for content in source_content],
            metadata={
                "generation_date": datetime.now().isoformat(),
                "source_count": len(source_content),
                "content_analysis": content_analysis,
                "generation_params": kwargs
            }
        )
        
        # 评估生成质量
        generated_doc.quality_score = self._evaluate_generated_quality(generated_doc)
        
        return generated_doc
    
    def _generate_content_from_template(self, 
                                      template: ContentTemplate,
                                      source_content: List[Dict[str, Any]],
                                      content_analysis: Dict[str, Any],
                                      title: str,
                                      **kwargs) -> str:
        """基于模板生成内容"""
        
        # 合并所有源内容
        combined_content = self._combine_source_content(source_content)
        
        # 生成各部分内容
        sections = {}
        
        for section_name, section_description in template.structure.items():
            if section_name in template.required_sections or kwargs.get(f"include_{section_name}", True):
                section_content = self._generate_section(
                    section_name, section_description, combined_content, content_analysis, **kwargs
                )
                sections[section_name] = section_content
        
        # 组合成完整文档
        return self._assemble_document(sections, template, title)
    
    def _combine_source_content(self, source_content: List[Dict[str, Any]]) -> str:
        """合并源内容"""
        combined = []
        
        for content in source_content:
            title = content.get('title', '')
            text_content = self._extract_text_from_content(content.get('content', ''))
            
            if title and text_content:
                combined.append(f"# {title}\n\n{text_content}\n\n")
        
        return "".join(combined)
    
    def _generate_section(self, 
                         section_name: str,
                         section_description: str,
                         combined_content: str,
                         content_analysis: Dict[str, Any],
                         **kwargs) -> str:
        """生成文档的各个部分"""
        
        section_generators = {
            "overview": self._generate_overview,
            "prerequisites": self._generate_prerequisites,
            "step_by_step": self._generate_step_by_step,
            "examples": self._generate_examples,
            "troubleshooting": self._generate_troubleshooting,
            "references": self._generate_references,
            "introduction": self._generate_introduction,
            "getting_started": self._generate_getting_started,
            "features": self._generate_features,
            "usage_guide": self._generate_usage_guide,
            "faq": self._generate_faq,
            "authentication": self._generate_authentication,
            "endpoints": self._generate_endpoints,
            "error_codes": self._generate_error_codes,
            "principles": self._generate_principles,
            "guidelines": self._generate_guidelines,
            "checklist": self._generate_checklist
        }
        
        generator = section_generators.get(section_name)
        if generator:
            return generator(combined_content, content_analysis, **kwargs)
        else:
            return self._generate_generic_section(section_name, section_description, combined_content, **kwargs)
    
    def _generate_overview(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成概述部分"""
        main_topics = list(analysis.get("topics", {}).keys())[:3]
        
        overview = f"""## 概述

本文档提供了关于{', '.join(main_topics)}的完整指南。基于团队现有经验和最佳实践，帮助读者快速理解和应用相关知识。

### 目标读者
- 技术开发人员
- 系统架构师
- 项目管理人员

### 文档结构
本文档包含以下主要内容：
"""
        
        # 添加基于分析的建议内容
        if analysis.get("recommendations"):
            overview += "\n### 重要提醒\n"
            for rec in analysis["recommendations"][:2]:
                overview += f"- {rec}\n"
        
        return overview
    
    def _generate_prerequisites(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成前置条件部分"""
        return f"""## 前置条件

在开始之前，请确保满足以下条件：

### 技术要求
- 具备基础的编程知识
- 熟悉相关开发环境
- 了解基本的系统架构概念

### 环境准备
- 已安装必要的开发工具
- 已获得相应的访问权限
- 已配置好开发环境

### 知识准备
- 阅读相关的基础文档
- 了解相关的核心概念
- 熟悉常用的术语和定义
"""
    
    def _generate_step_by_step(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成步骤指南"""
        return f"""## 详细步骤

### 步骤1：准备工作
1. 确认环境配置正确
2. 检查所需权限
3. 准备必要的资源

### 步骤2：核心操作
1. 按照标准流程执行
2. 注意关键检查点
3. 记录重要信息

### 步骤3：验证和测试
1. 验证操作结果
2. 进行必要的测试
3. 确认功能正常

### 步骤4：后续处理
1. 清理临时资源
2. 更新相关文档
3. 通知相关人员
"""
    
    def _generate_examples(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成示例部分"""
        return f"""## 代码示例

### 基础示例
```python
# 基础用法示例
import requests

# 设置基础参数
base_url = "https://api.example.com"
headers = {{
    "Content-Type": "application/json",
    "Authorization": "Bearer YOUR_TOKEN"
}}

# 执行请求
response = requests.get(f"{{base_url}}/endpoint", headers=headers)
print(response.json())
```

### 高级示例
```python
# 高级用法示例
import asyncio
import aiohttp

async def advanced_example():
    async with aiohttp.ClientSession() as session:
        # 异步处理多个请求
        tasks = []
        for i in range(5):
            task = fetch_data(session, f"endpoint/{{i}}")
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        return results
```

### 常见场景
1. **数据查询场景**：展示如何查询特定数据
2. **数据处理场景**：展示如何处理和转换数据
3. **错误处理场景**：展示如何处理异常情况
"""
    
    def _generate_troubleshooting(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成故障排除部分"""
        return f"""## 常见问题

### 问题1：连接失败
**症状**：无法建立连接
**原因**：网络问题或配置错误
**解决方案**：
1. 检查网络连接
2. 验证配置参数
3. 确认服务端状态

### 问题2：权限错误
**症状**：返回403错误
**原因**：权限不足或令牌过期
**解决方案**：
1. 检查用户权限
2. 更新访问令牌
3. 联系管理员

### 问题3：性能问题
**症状**：响应时间过长
**原因**：数据量过大或查询不优化
**解决方案**：
1. 优化查询条件
2. 增加缓存机制
3. 分批处理数据
"""
    
    def _generate_references(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成参考资料部分"""
        return f"""## 参考资料

### 官方文档
- [官方API文档](https://docs.example.com/api)
- [开发者指南](https://docs.example.com/guide)
- [最佳实践](https://docs.example.com/best-practices)

### 相关资源
- GitHub仓库：https://github.com/example/project
- 社区论坛：https://community.example.com
- 技术支持：support@example.com

### 相关文档
- 系统架构设计
- 数据库设计文档
- 部署运维指南
"""
    
    def _generate_introduction(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成介绍部分"""
        return f"""## 产品介绍

欢迎使用我们的产品！本文档将帮助您快速了解和使用各项功能。

### 产品概述
{kwargs.get('product_description', '本产品提供了完整的解决方案，帮助用户高效完成相关工作。')}

### 主要特性
- **易用性**：简洁直观的用户界面
- **功能性**：丰富的功能模块
- **可靠性**：稳定可靠的系统性能
- **扩展性**：灵活的扩展能力

### 目标用户
本产品适合以下用户群体：
- 初学者用户
- 专业用户
- 企业用户
"""
    
    def _generate_getting_started(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成快速开始部分"""
        return f"""## 快速开始

### 第一步：注册账户
1. 访问注册页面
2. 填写必要信息
3. 验证邮箱地址
4. 登录系统

### 第二步：基础设置
1. 完善个人资料
2. 配置偏好设置
3. 了解基本功能
4. 导入初始数据

### 第三步：核心功能
1. 创建第一个项目
2. 添加必要资源
3. 配置工作流
4. 开始使用

### 完成！
恭喜您完成了基础设置，可以开始使用产品的核心功能了。
"""
    
    def _generate_features(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成功能说明部分"""
        return f"""## 功能说明

### 核心功能
#### 功能1：数据管理
- **描述**：提供完整的数据管理能力
- **用途**：创建、编辑、删除数据
- **优势**：操作简单，响应快速

#### 功能2：用户协作
- **描述**：支持团队协作功能
- **用途**：共享资源，协同工作
- **优势**：实时同步，版本控制

#### 功能3：报表分析
- **描述**：生成各类分析报表
- **用途**：数据可视化，趋势分析
- **优势**：图表丰富，导出方便

### 高级功能
1. **自动化工作流**：减少重复性工作
2. **自定义集成**：与其他系统集成
3. **高级分析**：深度数据挖掘
"""
    
    def _generate_usage_guide(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成使用指南部分"""
        return f"""## 使用指南

### 基本操作
#### 登录系统
1. 打开登录页面
2. 输入用户名密码
3. 点击登录按钮
4. 进入主界面

#### 导航界面
- **顶部菜单**：主要功能入口
- **侧边栏**：快速访问功能
- **主工作区**：核心操作区域
- **底部状态栏**：系统状态信息

### 高级操作
#### 批量处理
1. 选择多个项目
2. 选择批量操作类型
3. 配置操作参数
4. 执行批量操作

#### 自定义设置
1. 进入设置页面
2. 选择设置类别
3. 修改相关参数
4. 保存设置
"""
    
    def _generate_faq(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成FAQ部分"""
        return f"""## 常见问题

### Q1: 如何重置密码？
**A**: 在登录页面点击"忘记密码"，按照提示操作即可重置密码。

### Q2: 支持哪些文件格式？
**A**: 支持常见的文件格式，包括PDF、Word、Excel、图片等。

### Q3: 如何联系技术支持？
**A**: 可以通过以下方式联系技术支持：
- 邮箱：support@example.com
- 电话：400-123-4567
- 在线客服：工作日9:00-18:00

### Q4: 数据安全性如何保障？
**A**: 我们采用多重安全措施保护用户数据：
- 数据加密传输和存储
- 定期安全审计
- 权限控制管理
- 备份恢复机制
"""
    
    def _generate_authentication(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成认证部分"""
        return f"""## 认证方式

### API Key认证
```http
Authorization: Bearer YOUR_API_KEY
```

### OAuth 2.0认证
1. **获取授权码**
   ```
   GET /oauth/authorize?client_id={CLIENT_ID}&response_type=code
   ```

2. **获取访问令牌**
   ```
   POST /oauth/token
   {{
       "grant_type": "authorization_code",
       "code": "AUTHORIZATION_CODE",
       "client_id": "{CLIENT_ID}",
       "client_secret": "{CLIENT_SECRET}"
   }}
   ```

3. **使用访问令牌**
   ```http
   Authorization: Bearer {ACCESS_TOKEN}
   ```

### 权限范围
- `read`: 读取数据权限
- `write`: 写入数据权限
- `admin`: 管理权限
"""
    
    def _generate_endpoints(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成接口端点部分"""
        return f"""## 接口端点

### 用户管理
#### 获取用户信息
```
GET /api/v1/users/{user_id}
```
**参数：**
- `user_id`: 用户ID（路径参数）

**响应：**
```json
{{
    "id": "12345",
    "name": "张三",
    "email": "zhangsan@example.com",
    "created_at": "2024-01-01T00:00:00Z"
}}
```

#### 创建用户
```
POST /api/v1/users
```
**请求体：**
```json
{{
    "name": "李四",
    "email": "lisi@example.com"
}}
```

### 数据操作
#### 查询数据
```
GET /api/v1/data?filter={filter}&sort={sort}&limit={limit}
```
**查询参数：**
- `filter`: 过滤条件
- `sort`: 排序字段
- `limit`: 返回数量限制
"""
    
    def _generate_error_codes(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成错误码部分"""
        return f"""## 错误码

### 2xx 成功
- `200 OK`: 请求成功
- `201 Created`: 资源创建成功
- `204 No Content`: 请求成功，无返回内容

### 4xx 客户端错误
- `400 Bad Request`: 请求参数错误
- `401 Unauthorized`: 未认证
- `403 Forbidden`: 权限不足
- `404 Not Found`: 资源不存在
- `429 Too Many Requests`: 请求频率超限

### 5xx 服务器错误
- `500 Internal Server Error`: 服务器内部错误
- `502 Bad Gateway`: 网关错误
- `503 Service Unavailable`: 服务不可用

### 业务错误码
```json
{{
    "code": "INVALID_PARAMETER",
    "message": "参数验证失败",
    "details": {{
        "field": "email",
        "reason": "邮箱格式不正确"
    }}
}}
```
"""
    
    def _generate_principles(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成核心原则部分"""
        return f"""## 核心原则

### 1. 简洁性原则
保持代码和设计的简洁明了，避免过度复杂化。

**实践要点：**
- 遵循KISS原则（Keep It Simple, Stupid）
- 减少不必要的抽象层次
- 优先选择简单的解决方案

### 2. 可维护性原则
编写易于理解和维护的代码。

**实践要点：**
- 使用清晰的命名
- 添加必要的注释
- 遵循编码规范
- 编写单元测试

### 3. 可扩展性原则
设计具有良好扩展性的架构。

**实践要点：**
- 模块化设计
- 松耦合架构
- 预留扩展点
- 支持插件机制
"""
    
    def _generate_guidelines(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成具体指导部分"""
        return f"""## 具体指导

### 编码规范
#### 命名规范
- 使用有意义的变量名和函数名
- 遵循驼峰命名法或下划线命名法
- 避免使用缩写，除非是行业标准

#### 代码结构
```python
# 好的示例
def calculate_user_score(user_data):
    # 计算用户评分
    if not user_data:
        return 0
    
    score = sum(user_data['ratings']) / len(user_data['ratings'])
    return round(score, 2)

# 不好的示例
def calc(usd):
    # 计算
    if not usd: return 0
    s = sum(usd['r']) / len(usd['r'])
    return round(s, 2)
```

### 安全实践
#### 输入验证
- 验证所有用户输入
- 使用参数化查询防止SQL注入
- 对特殊字符进行转义

#### 错误处理
- 不要暴露敏感信息
- 记录详细的错误日志
- 提供友好的错误提示
"""
    
    def _generate_checklist(self, content: str, analysis: Dict[str, Any], **kwargs) -> str:
        """生成检查清单部分"""
        return f"""## 检查清单

### 代码提交前检查
- [ ] 代码通过所有测试
- [ ] 遵循编码规范
- [ ] 添加必要的注释
- [ ] 更新相关文档
- [ ] 进行代码审查

### 部署前检查
- [ ] 在测试环境验证通过
- [ ] 备份数据和配置
- [ ] 确认回滚方案
- [ ] 通知相关人员
- [ ] 监控系统状态

### 文档发布前检查
- [ ] 内容准确无误
- [ ] 格式规范统一
- [ ] 链接有效可用
- [ ] 图片清晰显示
- [ ] 语言通顺易懂
"""
    
    def _generate_generic_section(self, section_name: str, section_description: str, content: str, **kwargs) -> str:
        """生成通用部分"""
        return f"""## {section_description}

基于现有内容和最佳实践，这里提供{section_description}的相关信息。

### 主要内容
本节将详细介绍{section_description}的核心概念和实现方法。

### 实施建议
1. 充分理解相关概念
2. 按照标准流程操作
3. 注意关键检查点
4. 及时记录和反馈

### 相关资源
更多详细信息，请参考相关文档和资源。
"""
    
    def _assemble_document(self, sections: Dict[str, str], template: ContentTemplate, title: str) -> str:
        """组装完整文档"""
        document_parts = []
        
        # 添加文档标题
        document_parts.append(f"# {title}\n")
        
        # 添加文档信息
        document_parts.append(f"""> **文档信息**
> - 类型：{template.name}
> - 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
> - 质量评分：{self._calculate_overall_quality(sections):.2f}/1.0
> 
""")
        
        # 按模板结构添加各部分
        for section_name in template.structure.keys():
            if section_name in sections:
                document_parts.append(sections[section_name])
                document_parts.append("\n")
        
        # 添加页脚
        document_parts.append("---\n")
        document_parts.append(f"*本文档由Confluence文档生成器自动生成*\n")
        document_parts.append(f"*最后更新：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
        
        return "".join(document_parts)
    
    def _calculate_overall_quality(self, sections: Dict[str, str]) -> float:
        """计算整体质量评分"""
        if not sections:
            return 0.0
        
        # 基于各部分长度和完整性计算质量
        total_length = sum(len(section) for section in sections.values())
        section_count = len(sections)
        
        # 基础质量评分逻辑
        length_score = min(total_length / 5000, 0.5)  # 最多0.5分
        completeness_score = min(section_count / 8, 0.5)  # 最多0.5分
        
        return length_score + completeness_score
    
    def _evaluate_generated_quality(self, document: GeneratedDocument) -> float:
        """评估生成文档的质量"""
        if not document.content:
            return 0.0
        
        score = 0.0
        
        # 内容长度评分
        word_count = len(document.content.split())
        if word_count > 1000:
            score += 0.3
        elif word_count > 500:
            score += 0.2
        
        # 结构完整性评分
        required_sections = self.templates[document.document_type].required_sections
        for section in required_sections:
            if section.lower() in document.content.lower():
                score += 0.1
        
        # 技术深度评分
        tech_indicators = ['代码', '示例', 'API', '配置', '部署']
        tech_count = sum(1 for indicator in tech_indicators if indicator in document.content)
        score += min(tech_count * 0.05, 0.2)
        
        # 格式规范性评分
        if '# ' in document.content and '## ' in document.content:
            score += 0.2
        
        return min(score, 1.0)
    
    def save_generated_document(self, document: GeneratedDocument, 
                              format_type: str = "markdown") -> str:
        """保存生成的文档"""
        
        # 创建文件名
        safe_title = re.sub(r'[<>:"/\\|?*]', '_', document.title)
        filename = f"{safe_title}_{document.generated_at.strftime('%Y%m%d_%H%M%S')}"
        
        if format_type == "markdown":
            filepath = self.generated_dir / f"{filename}.md"
            content = document.content
        elif format_type == "json":
            filepath = self.generated_dir / f"{filename}.json"
            content = json.dumps({
                "title": document.title,
                "content": document.content,
                "document_type": document.document_type.value,
                "space_key": document.space_key,
                "quality_score": document.quality_score,
                "generated_at": document.generated_at.isoformat(),
                "source_pages": document.source_pages,
                "metadata": document.metadata
            }, ensure_ascii=False, indent=2)
        elif format_type == "html":
            filepath = self.generated_dir / f"{filename}.html"
            content = self._convert_to_html(document.content)
        else:
            raise ValueError(f"不支持的格式: {format_type}")
        
        # 保存文件
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"生成的文档已保存: {filepath}")
        return str(filepath)
    
    def _convert_to_html(self, markdown_content: str) -> str:
        """将Markdown转换为HTML"""
        # 简单的Markdown到HTML转换
        html = markdown_content
        
        # 转换标题
        html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        
        # 转换粗体和斜体
        html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
        
        # 转换代码块
        html = re.sub(r'```python\n(.*?)\n```', r'<pre><code class="language-python">\1</code></pre>', html, flags=re.DOTALL)
        html = re.sub(r'```(.*?)\n```', r'<pre><code>\1</code></pre>', html, flags=re.DOTALL)
        
        # 转换引用
        html = re.sub(r'^> (.+)$', r'<blockquote>\1</blockquote>', html, flags=re.MULTILINE)
        
        # 转换段落
        paragraphs = html.split('\n\n')
        html_paragraphs = []
        
        for para in paragraphs:
            para = para.strip()
            if para and not para.startswith('<'):
                html_paragraphs.append(f'<p>{para}</p>')
            else:
                html_paragraphs.append(para)
        
        return '\n'.join(html_paragraphs)
    
    def generate_batch_documents(self, 
                               source_content: List[Dict[str, Any]],
                               generation_plan: List[Dict[str, Any]]) -> List[GeneratedDocument]:
        """批量生成文档"""
        generated_documents = []
        
        for plan in generation_plan:
            try:
                doc_type = DocumentType(plan["document_type"])
                title = plan["title"]
                space_key = plan["space_key"]
                
                # 过滤相关源内容
                relevant_content = self._filter_relevant_content(
                    source_content, 
                    plan.get("filter_criteria", {})
                )
                
                # 生成文档
                document = self.generate_document(
                    relevant_content,
                    doc_type,
                    title,
                    space_key,
                    **plan.get("generation_params", {})
                )
                
                generated_documents.append(document)
                logger.info(f"成功生成文档: {title}")
                
            except Exception as e:
                logger.error(f"生成文档失败 {plan.get('title', 'unknown')}: {str(e)}")
                continue
        
        return generated_documents
    
    def _filter_relevant_content(self, source_content: List[Dict[str, Any]], 
                                filter_criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """过滤相关内容"""
        if not filter_criteria:
            return source_content
        
        filtered_content = []
        
        for content in source_content:
            # 按空间过滤
            if filter_criteria.get("space_key"):
                if content.get("space_key") != filter_criteria["space_key"]:
                    continue
            
            # 按关键词过滤
            if filter_criteria.get("keywords"):
                content_text = f"{content.get('title', '')} {content.get('content', '')}".lower()
                if not any(keyword.lower() in content_text for keyword in filter_criteria["keywords"]):
                    continue
            
            # 按日期过滤
            if filter_criteria.get("date_from"):
                # 这里需要实现日期比较逻辑
                pass
            
            filtered_content.append(content)
        
        return filtered_content
    
    def generate_generation_report(self, generated_documents: List[GeneratedDocument]) -> str:
        """生成生成报告"""
        report_data = {
            "generation_summary": {
                "total_documents": len(generated_documents),
                "generation_date": datetime.now().isoformat(),
                "document_types": {},
                "quality_stats": {
                    "avg_quality": 0.0,
                    "high_quality_count": 0,
                    "medium_quality_count": 0,
                    "low_quality_count": 0
                }
            },
            "documents": []
        }
        
        quality_scores = []
        
        for doc in generated_documents:
            doc_type = doc.document_type.value
            report_data["generation_summary"]["document_types"][doc_type] = \
                report_data["generation_summary"]["document_types"].get(doc_type, 0) + 1
            
            quality_scores.append(doc.quality_score)
            
            # 质量分级
            if doc.quality_score >= 0.8:
                report_data["generation_summary"]["quality_stats"]["high_quality_count"] += 1
            elif doc.quality_score >= 0.5:
                report_data["generation_summary"]["quality_stats"]["medium_quality_count"] += 1
            else:
                report_data["generation_summary"]["quality_stats"]["low_quality_count"] += 1
            
            report_data["documents"].append({
                "title": doc.title,
                "type": doc_type,
                "space_key": doc.space_key,
                "quality_score": doc.quality_score,
                "word_count": len(doc.content.split()),
                "source_pages": len(doc.source_pages),
                "tags": doc.tags
            })
        
        # 计算平均质量
        if quality_scores:
            report_data["generation_summary"]["quality_stats"]["avg_quality"] = sum(quality_scores) / len(quality_scores)
        
        # 保存报告
        report_file = self.reports_dir / f"generation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"生成报告已保存: {report_file}")
        return str(report_file)