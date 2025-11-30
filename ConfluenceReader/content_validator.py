#!/usr/bin/env python3
"""
内容验证器和质量控制模块 - 确保生成内容的质量和准确性
"""

import re
import json
import hashlib
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging
from enum import Enum

# 导入DocumentType，如果不可用则创建简化版本
try:
    from document_generator import DocumentType
except ImportError:
    class DocumentType(Enum):
        TECHNICAL_GUIDE = "technical_guide"
        API_DOCUMENTATION = "api_documentation"
        USER_MANUAL = "user_manual"
        TROUBLESHOOTING = "troubleshooting"
        BEST_PRACTICES = "best_practices"
        MEETING_NOTES = "meeting_notes"
        PROJECT_PLAN = "project_plan"
        KNOWLEDGE_BASE = "knowledge_base"

logger = logging.getLogger(__name__)

class ValidationLevel(Enum):
    """验证级别"""
    BASIC = "basic"           # 基础验证
    STANDARD = "standard"     # 标准验证
    STRICT = "strict"        # 严格验证
    EXPERT = "expert"        # 专家级验证

class ValidationType(Enum):
    """验证类型"""
    SYNTAX = "syntax"                    # 语法验证
    SEMANTIC = "semantic"               # 语义验证
    FACTUAL = "factual"                 # 事实验证
    TECHNICAL = "technical"              # 技术验证
    STYLE = "style"                     # 风格验证
    COMPLETENESS = "completeness"        # 完整性验证
    CONSISTENCY = "consistency"          # 一致性验证
    ORIGINALITY = "originality"          # 原创性验证

@dataclass
class ValidationIssue:
    """验证问题"""
    validation_type: ValidationType
    severity: int  # 1-5，严重程度
    description: str
    location: str
    suggestion: str
    original_text: str = ""
    suggested_text: str = ""
    confidence: float = 0.8  # 0-1，置信度

@dataclass
class ValidationResult:
    """验证结果"""
    is_valid: bool
    overall_score: float  # 0-100
    issues: List[ValidationIssue]
    validation_level: ValidationLevel
    validation_time: datetime
    content_hash: str
    quality_metrics: Dict[str, float]
    recommendations: List[str]

class ContentValidator:
    """内容验证器"""
    
    def __init__(self, validation_level: ValidationLevel = ValidationLevel.STANDARD):
        self.validation_level = validation_level
        
        # 技术术语词典
        self.technical_terms = {
            'api', 'rest', 'json', 'xml', 'http', 'https', 'oauth', 'jwt',
            'database', 'sql', 'nosql', 'cache', 'redis', 'mongodb', 'mysql',
            'docker', 'kubernetes', 'ci/cd', 'devops', 'microservice', 'architecture',
            'algorithm', 'function', 'class', 'interface', 'module', 'package',
            'variable', 'constant', 'loop', 'condition', 'exception', 'debug',
            'test', 'unit', 'integration', 'performance', 'security', 'scalability',
            'frontend', 'backend', 'fullstack', 'framework', 'library', 'dependency'
        }
        
        # 常见技术错误模式
        self.technical_errors = {
            r'\b[A-Z]+\s+[A-Z]+\b': "可能存在大小写错误的技术术语",
            r'\b\d+\.\d+\.\d+\.\d+\b': "IP地址格式，需要验证是否正确",
            r'\b\w+@\w+\.\w+\b': "邮箱地址格式，需要验证是否正确",
            r'\bhttps?://[^\s]+\b': "URL格式，需要验证是否可访问"
        }
        
        # 风格指南
        self.style_guidelines = {
            "sentence_length_max": 50,  # 最大句子长度
            "paragraph_length_max": 200,  # 最大段落长度
            "heading_consistency": True,  # 标题一致性
            "list_format_consistency": True,  # 列表格式一致性
            "code_format_consistency": True,  # 代码格式一致性
        }
        
        # 完整性检查清单
        self.completeness_checklist = {
            DocumentType.TECHNICAL_GUIDE: ["overview", "prerequisites", "steps", "examples"],
            DocumentType.API_DOCUMENTATION: ["overview", "authentication", "endpoints", "examples"],
            DocumentType.USER_MANUAL: ["introduction", "getting_started", "usage", "faq"],
            DocumentType.TROUBLESHOOTING: ["symptoms", "causes", "solutions"],
            DocumentType.BEST_PRACTICES: ["principles", "guidelines", "examples"]
        }
    
    def validate_content(self, 
                        title: str, 
                        content: str, 
                        document_type: Optional[str] = None,
                        source_references: Optional[List[str]] = None) -> ValidationResult:
        """验证内容"""
        
        logger.info(f"开始验证内容: {title}")
        
        issues = []
        quality_metrics = {}
        recommendations = []
        
        # 基础验证
        if self.validation_level.value in ["basic", "standard", "strict", "expert"]:
            issues.extend(self._validate_syntax(content))
            quality_metrics["syntax_score"] = self._calculate_syntax_score(content, issues)
        
        # 标准验证
        if self.validation_level.value in ["standard", "strict", "expert"]:
            issues.extend(self._validate_semantic(content))
            issues.extend(self._validate_style(content))
            quality_metrics["semantic_score"] = self._calculate_semantic_score(content, issues)
            quality_metrics["style_score"] = self._calculate_style_score(content, issues)
        
        # 严格验证
        if self.validation_level.value in ["strict", "expert"]:
            issues.extend(self._validate_technical_accuracy(content))
            issues.extend(self._validate_completeness(content, document_type))
            issues.extend(self._validate_consistency(content))
            quality_metrics["technical_score"] = self._calculate_technical_score(content, issues)
            quality_metrics["completeness_score"] = self._calculate_completeness_score(content, document_type, issues)
            quality_metrics["consistency_score"] = self._calculate_consistency_score(content, issues)
        
        # 专家级验证
        if self.validation_level.value == "expert":
            issues.extend(self._validate_factual_accuracy(content, source_references))
            issues.extend(self._validate_originality(content))
            quality_metrics["factual_score"] = self._calculate_factual_score(content, issues)
            quality_metrics["originality_score"] = self._calculate_originality_score(content, issues)
        
        # 计算总体评分
        overall_score = self._calculate_overall_score(quality_metrics, issues)
        
        # 生成建议
        recommendations = self._generate_recommendations(issues, quality_metrics)
        
        # 生成内容哈希
        content_hash = hashlib.md5(f"{title}\n{content}".encode()).hexdigest()
        
        result = ValidationResult(
            is_valid=overall_score >= 70,  # 70分以上认为有效
            overall_score=overall_score,
            issues=issues,
            validation_level=self.validation_level,
            validation_time=datetime.now(),
            content_hash=content_hash,
            quality_metrics=quality_metrics,
            recommendations=recommendations
        )
        
        logger.info(f"内容验证完成: {title} - 评分: {overall_score:.1f}")
        return result
    
    def _validate_syntax(self, content: str) -> List[ValidationIssue]:
        """验证语法"""
        issues = []
        
        # 检查基本的Markdown语法
        # 检查未闭合的代码块
        code_block_matches = re.findall(r'```', content)
        if len(code_block_matches) % 2 != 0:
            issues.append(ValidationIssue(
                validation_type=ValidationType.SYNTAX,
                severity=3,
                description="发现未闭合的代码块",
                location="代码块区域",
                suggestion="检查代码块标记是否成对出现"
            ))
        
        # 检查标题层次
        headings = re.findall(r'^#{1,6}\s+(.+)$', content, re.MULTILINE)
        if headings:
            levels = [len(re.match(r'^(#+)\s+', heading).group(1)) for heading in headings]
            for i in range(1, len(levels)):
                if levels[i] > levels[i-1] + 1:
                    issues.append(ValidationIssue(
                        validation_type=ValidationType.SYNTAX,
                        severity=2,
                        description=f"标题层次不连续: H{levels[i-1]} -> H{levels[i]}",
                        location=f"标题: {headings[i]}",
                        suggestion="使用连续的标题层次"
                    ))
        
        # 检查链接格式
        links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)
        for link_text, link_url in links:
            if not link_url.startswith(('http://', 'https://', '/', '#')):
                issues.append(ValidationIssue(
                    validation_type=ValidationType.SYNTAX,
                    severity=2,
                    description=f"链接格式可能不正确: {link_url}",
                    location=f"链接: {link_text}",
                    suggestion="使用完整的URL格式"
                ))
        
        return issues
    
    def _validate_semantic(self, content: str) -> List[ValidationIssue]:
        """验证语义"""
        issues = []
        
        # 检查逻辑一致性
        # 检查矛盾表述
        contradiction_patterns = [
            (r'必须\s*同时\s*不能', "逻辑矛盾：必须和不能同时使用"),
            (r'总是\s*有时', "逻辑矛盾：总是和有时矛盾"),
            (r'所有\s*部分', "逻辑矛盾：所有和部分矛盾")
        ]
        
        for pattern, description in contradiction_patterns:
            if re.search(pattern, content):
                issues.append(ValidationIssue(
                    validation_type=ValidationType.SEMANTIC,
                    severity=4,
                    description=description,
                    location="内容逻辑",
                    suggestion="检查并修正逻辑矛盾的表述"
                ))
        
        # 检查模糊表述
        vague_expressions = ['可能', '也许', '大概', '差不多', '一般来说']
        vague_count = sum(content.count(expr) for expr in vague_expressions)
        
        if vague_count > 5:  # 模糊表达过多
            issues.append(ValidationIssue(
                validation_type=ValidationType.SEMANTIC,
                severity=2,
                description=f"发现{vague_count}个模糊表达",
                location="全文",
                suggestion="使用更具体、明确的表达方式"
            ))
        
        # 检查未定义的技术术语
        undefined_terms = self._find_undefined_technical_terms(content)
        for term in undefined_terms[:3]:  # 最多报告3个
            issues.append(ValidationIssue(
                validation_type=ValidationType.SEMANTIC,
                severity=2,
                description=f"技术术语未定义或解释: '{term}'",
                location="技术术语",
                suggestion="在首次使用时定义技术术语"
            ))
        
        return issues
    
    def _validate_style(self, content: str) -> List[ValidationIssue]:
        """验证风格"""
        issues = []
        
        # 检查句子长度
        sentences = re.split(r'[。！？.!?]+', content)
        for i, sentence in enumerate(sentences):
            if len(sentence) > self.style_guidelines["sentence_length_max"]:
                issues.append(ValidationIssue(
                    validation_type=ValidationType.STYLE,
                    severity=2,
                    description=f"句子过长({len(sentence)}字符)",
                    location=f"第{i+1}句",
                    suggestion="将长句拆分为多个短句"
                ))
        
        # 检查段落长度
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        for i, paragraph in enumerate(paragraphs):
            if len(paragraph.split()) > self.style_guidelines["paragraph_length_max"]:
                issues.append(ValidationIssue(
                    validation_type=ValidationType.STYLE,
                    severity=2,
                    description=f"段落过长({len(paragraph.split())}词)",
                    location=f"第{i+1}段",
                    suggestion="将长段落拆分为多个短段落"
                ))
        
        # 检查标题格式一致性
        if self.style_guidelines.get("heading_consistency"):
            headings = re.findall(r'^#{1,6}\s+(.+)$', content, re.MULTILINE)
            if headings:
                # 检查标题结尾标点一致性
                has_punctuation = [bool(re.search(r'[。！？.!?]$', heading)) for heading in headings]
                if not all(has_punctuation) and any(has_punctuation):
                    issues.append(ValidationIssue(
                        validation_type=ValidationType.STYLE,
                        severity=1,
                        description="标题格式不一致：标点使用不统一",
                        location="标题部分",
                        suggestion="统一标题的标点格式"
                    ))
        
        # 检查被动语态使用
        passive_patterns = [
            r'被\w+',  # 中文被动
            r'\b\w+ed\b.*by\b',  # 英文被动
            r'\bis\s+\w+ed\b',  # 英文被动
            r'\bare\s+\w+ed\b'   # 英文被动
        ]
        
        passive_count = 0
        for pattern in passive_patterns:
            passive_count += len(re.findall(pattern, content, re.IGNORECASE))
        
        if passive_count > 10:  # 被动语态过多
            issues.append(ValidationIssue(
                validation_type=ValidationType.STYLE,
                severity=1,
                description=f"发现{passive_count}处被动语态",
                location="全文",
                suggestion="适当使用主动语态，提高可读性"
            ))
        
        return issues
    
    def _validate_technical_accuracy(self, content: str) -> List[ValidationIssue]:
        """验证技术准确性"""
        issues = []
        
        # 检查过时的技术术语
        outdated_terms = {
            'flash': 'Flash已被现代浏览器淘汰',
            'silverlight': 'Silverlight已被微软停止支持',
            'activex': 'ActiveX存在安全风险，不推荐使用',
            'applet': 'Java Applet已被淘汰'
        }
        
        for term, reason in outdated_terms.items():
            if term.lower() in content.lower():
                issues.append(ValidationIssue(
                    validation_type=ValidationType.TECHNICAL,
                    severity=3,
                    description=f"可能使用过时的技术术语: '{term}'",
                    location="技术术语",
                    suggestion=f"建议更新：{reason}"
                ))
        
        # 检查技术术语使用的一致性
        tech_terms_used = []
        content_lower = content.lower()
        
        for term in self.technical_terms:
            if term.lower() in content_lower:
                tech_terms_used.append(term)
        
        # 检查技术术语的上下文使用
        for term in tech_terms_used[:5]:  # 检查前5个技术术语
            contexts = self._extract_term_contexts(content, term)
            for context in contexts[:2]:  # 检查前2个上下文
                if self._is_term_misused(term, context):
                    issues.append(ValidationIssue(
                        validation_type=ValidationType.TECHNICAL,
                        severity=3,
                        description=f"技术术语'{term}'可能在上下文中使用不当",
                        location="技术内容",
                        suggestion=f"请确认'{term}'在此上下文中的使用是否正确"
                    ))
        
        # 检查代码示例
        code_blocks = re.findall(r'```(.*?)```', content, re.DOTALL)
        for i, code_block in enumerate(code_blocks):
            code_issues = self._validate_code_example(code_block)
            for issue in code_issues:
                issues.append(ValidationIssue(
                    validation_type=ValidationType.TECHNICAL,
                    severity=issue["severity"],
                    description=f"代码示例{i+1}: {issue['description']}",
                    location="代码示例",
                    suggestion=issue["suggestion"]
                ))
        
        return issues
    
    def _validate_completeness(self, content: str, document_type: Optional[str]) -> List[ValidationIssue]:
        """验证完整性"""
        issues = []
        
        if not document_type:
            return issues
        
        # 获取文档类型的完整性检查清单
        required_sections = self.completeness_checklist.get(document_type, [])
        
        for section in required_sections:
            if not self._has_section(content, section):
                issues.append(ValidationIssue(
                    validation_type=ValidationType.COMPLETENESS,
                    severity=3,
                    description=f"缺少必需章节: '{section}'",
                    location="文档结构",
                    suggestion=f"建议添加'{section}'章节"
                ))
        
        # 检查基本信息
        if len(content.split()) < 50:
            issues.append(ValidationIssue(
                validation_type=ValidationType.COMPLETENESS,
                severity=4,
                description="内容过短，可能缺少必要信息",
                location="文档长度",
                suggestion="扩展内容，提供更多详细信息"
            ))
        
        # 检查示例和代码
        if self._is_technical_content(content):
            if '```' not in content:
                issues.append(ValidationIssue(
                    validation_type=ValidationType.COMPLETENESS,
                    severity=2,
                    description="技术文档缺少代码示例",
                    location="代码示例",
                    suggestion="添加相关的代码示例"
                ))
        
        return issues
    
    def _validate_consistency(self, content: str) -> List[ValidationIssue]:
        """验证一致性"""
        issues = []
        
        # 检查术语使用的一致性
        term_variations = {}
        
        # 查找技术术语的不同变体
        for term in self.technical_terms:
            variations = self._find_term_variations(content, term)
            if len(variations) > 1:
                term_variations[term] = variations
        
        for term, variations in term_variations.items():
            if len(variations) > 1:
                issues.append(ValidationIssue(
                    validation_type=ValidationType.CONSISTENCY,
                    severity=2,
                    description=f"术语'{term}'使用不一致: {', '.join(variations[:3])}",
                    location="术语使用",
                    suggestion=f"统一使用'{term}'或其标准形式"
                ))
        
        # 检查格式一致性
        # 检查标题格式
        headings = re.findall(r'^#{1,6}\s+(.+)$', content, re.MULTILINE)
        if headings:
            # 检查标题大小写一致性
            title_cases = []
            for heading in headings:
                if heading.isupper():
                    title_cases.append("UPPER")
                elif heading.islower():
                    title_cases.append("lower")
                elif heading.istitle():
                    title_cases.append("Title")
                else:
                    title_cases.append("Mixed")
            
            if len(set(title_cases)) > 1:
                issues.append(ValidationIssue(
                    validation_type=ValidationType.CONSISTENCY,
                    severity=1,
                    description="标题大小写格式不一致",
                    location="标题格式",
                    suggestion="统一标题的大小写格式"
                ))
        
        # 检查列表格式一致性
        list_items = re.findall(r'^\s*[-*+]\s+(.+)$', content, re.MULTILINE)
        if list_items:
            # 检查列表项结尾标点
            endings = []
            for item in list_items:
                if item.rstrip().endswith(('。', '.', '！', '!', '？', '?')):
                    endings.append("punctuation")
                else:
                    endings.append("none")
            
            if len(set(endings)) > 1:
                issues.append(ValidationIssue(
                    validation_type=ValidationType.CONSISTENCY,
                    severity=1,
                    description="列表项标点格式不一致",
                    location="列表格式",
                    suggestion="统一列表项的标点格式"
                ))
        
        return issues
    
    def _validate_factual_accuracy(self, content: str, source_references: Optional[List[str]]) -> List[ValidationIssue]:
        """验证事实准确性"""
        issues = []
        
        # 检查数字和日期的合理性
        numbers = re.findall(r'\b\d+\b', content)
        for number in numbers:
            num = int(number)
            if num > 1000000:  # 异常大的数字
                issues.append(ValidationIssue(
                    validation_type=ValidationType.FACTUAL,
                    severity=2,
                    description=f"发现异常大的数字: {number}",
                    location="数值内容",
                    suggestion="确认该数字是否正确"
                ))
        
        # 检查日期格式和合理性
        dates = re.findall(r'\b\d{4}-\d{1,2}-\d{1,2}\b', content)
        for date_str in dates:
            try:
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                if date_obj.year < 2000 or date_obj.year > datetime.now().year + 1:
                    issues.append(ValidationIssue(
                        validation_type=ValidationType.FACTUAL,
                        severity=3,
                        description=f"发现异常日期: {date_str}",
                        location="日期内容",
                        suggestion="确认该日期是否正确"
                    ))
            except ValueError:
                issues.append(ValidationIssue(
                    validation_type=ValidationType.FACTUAL,
                    severity=2,
                    description=f"日期格式错误: {date_str}",
                    location="日期格式",
                    suggestion="使用正确的日期格式 (YYYY-MM-DD)"
                ))
        
        # 检查版本号格式
        versions = re.findall(r'\bv?\d+\.\d+(\.\d+)?\b', content)
        for version in versions:
            parts = version.replace('v', '').split('.')
            if len(parts) > 3:
                issues.append(ValidationIssue(
                    validation_type=ValidationType.FACTUAL,
                    severity=1,
                    description=f"版本号格式异常: {version}",
                    location="版本信息",
                    suggestion="使用标准的版本号格式 (如: 1.2.3)"
                ))
        
        # 检查引用来源
        if source_references:
            citations = re.findall(r'\[\d+\]|\([^)]+\)', content)
            if len(citations) > len(source_references):
                issues.append(ValidationIssue(
                    validation_type=ValidationType.FACTUAL,
                    severity=2,
                    description="引用数量超过提供的参考源",
                    location="引用标注",
                    suggestion="确保所有引用都有对应的参考源"
                ))
        
        return issues
    
    def _validate_originality(self, content: str) -> List[ValidationIssue]:
        """验证原创性"""
        issues = []
        
        # 检查可能的抄袭迹象
        # 检查过度相似的内容块
        content_lines = content.split('\n')
        line_hashes = []
        
        for line in content_lines:
            if len(line.strip()) > 20:  # 只检查较长的行
                line_hash = hashlib.md5(line.strip().encode()).hexdigest()
                line_hashes.append(line_hash)
        
        # 检查重复的行（可能的自我抄袭）
        hash_counts = {}
        for hash_val in line_hashes:
            hash_counts[hash_val] = hash_counts.get(hash_val, 0) + 1
        
        repeated_lines = [hash_val for hash_val, count in hash_counts.items() if count > 2]
        if repeated_lines:
            issues.append(ValidationIssue(
                validation_type=ValidationType.ORIGINALITY,
                severity=2,
                description=f"发现{len(repeated_lines)}组重复内容",
                location="内容重复",
                suggestion="检查并消除重复内容，确保内容原创性"
            ))
        
        # 检查模板化内容过多
        template_patterns = [
            r'这是一个\w+文档',
            r'本文档提供了\w+',
            r'请按照以下步骤',
            r'注意事项：\n-',
            r'总结：\n'
        ]
        
        template_count = 0
        for pattern in template_patterns:
            template_count += len(re.findall(pattern, content, re.IGNORECASE))
        
        if template_count > 10:  # 模板化内容过多
            issues.append(ValidationIssue(
                validation_type=ValidationType.ORIGINALITY,
                severity=1,
                description="发现过多模板化内容",
                location="内容结构",
                suggestion="增加更多原创性和具体性的内容"
            ))
        
        return issues
    
    # 辅助方法
    def _find_undefined_technical_terms(self, content: str) -> List[str]:
        """查找未定义的技术术语"""
        undefined_terms = []
        content_lower = content.lower()
        
        for term in self.technical_terms:
            if term.lower() in content_lower:
                # 检查是否在首次使用时定义
                contexts = self._extract_term_contexts(content, term)
                for context in contexts[:1]:  # 检查第一个出现
                    if not self._is_term_defined(context, term):
                        undefined_terms.append(term)
                        break
        
        return undefined_terms
    
    def _extract_term_contexts(self, content: str, term: str) -> List[str]:
        """提取术语上下文"""
        contexts = []
        pattern = re.compile(r'.{0,50}' + re.escape(term) + r'.{0,50}', re.IGNORECASE)
        matches = pattern.findall(content)
        return matches
    
    def _is_term_defined(self, context: str, term: str) -> bool:
        """检查术语是否在上下文中被定义"""
        # 简单的定义检查
        definition_indicators = ['是', '指', '称为', '定义为', 'meaning', 'refers to', 'is defined as']
        
        for indicator in definition_indicators:
            if indicator in context:
                return True
        
        return False
    
    def _is_term_misused(self, term: str, context: str) -> bool:
        """检查术语是否被误用"""
        # 这里可以实现更复杂的术语使用检查
        # 目前返回False，表示没有检测到误用
        return False
    
    def _validate_code_example(self, code_block: str) -> List[Dict[str, Any]]:
        """验证代码示例"""
        issues = []
        
        # 基本的代码验证
        lines = code_block.strip().split('\n')
        
        # 检查代码结构
        if len(lines) < 2:
            issues.append({
                "severity": 2,
                "description": "代码示例过短，可能不完整",
                "suggestion": "提供更完整的代码示例"
            })
        
        # 检查Python代码（如果是Python）
        if 'python' in code_block.lower() or any('def ' in line or 'import ' in line for line in lines):
            # 检查缩进
            indentations = []
            for line in lines:
                if line.strip():  # 非空行
                    indent = len(line) - len(line.lstrip())
                    indentations.append(indent)
            
            # 检查缩进一致性（应该是4的倍数）
            if indentations:
                non_standard_indents = [indent for indent in indentations if indent % 4 != 0 and indent > 0]
                if non_standard_indents:
                    issues.append({
                        "severity": 1,
                        "description": "Python代码缩进不规范",
                        "suggestion": "使用4个空格作为缩进单位"
                    })
        
        return issues
    
    def _find_term_variations(self, content: str, term: str) -> List[str]:
        """查找术语的不同变体"""
        variations = set()
        
        # 查找不同的大小写变体
        content_lower = content.lower()
        term_lower = term.lower()
        
        # 原始形式
        if term_lower in content_lower:
            # 找出实际使用的大小写形式
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            matches = pattern.findall(content)
            variations.update(matches)
        
        # 复数形式（英文）
        if term.endswith('s'):
            singular = term[:-1]
            if singular.lower() in content_lower:
                variations.add(singular)
        else:
            plural = term + 's'
            if plural.lower() in content_lower:
                variations.add(plural)
        
        return list(variations)
    
    def _has_section(self, content: str, section_name: str) -> bool:
        """检查是否有指定章节"""
        section_patterns = [
            rf'##\s*{section_name}',
            rf'###\s*{section_name}',
            rf'{section_name}[:：]'
        ]
        
        for pattern in section_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return True
        
        return False
    
    def _is_technical_content(self, content: str) -> bool:
        """判断是否为技术内容"""
        content_lower = content.lower()
        tech_term_count = sum(1 for term in self.technical_terms if term.lower() in content_lower)
        return tech_term_count >= 3
    
    def _calculate_syntax_score(self, content: str, issues: List[ValidationIssue]) -> float:
        """计算语法评分"""
        base_score = 100.0
        syntax_issues = [issue for issue in issues if issue.validation_type == ValidationType.SYNTAX]
        
        for issue in syntax_issues:
            base_score -= issue.severity * 5
        
        return max(0, base_score)
    
    def _calculate_semantic_score(self, content: str, issues: List[ValidationIssue]) -> float:
        """计算语义评分"""
        base_score = 100.0
        semantic_issues = [issue for issue in issues if issue.validation_type == ValidationType.SEMANTIC]
        
        for issue in semantic_issues:
            base_score -= issue.severity * 8
        
        return max(0, base_score)
    
    def _calculate_style_score(self, content: str, issues: List[ValidationIssue]) -> float:
        """计算风格评分"""
        base_score = 100.0
        style_issues = [issue for issue in issues if issue.validation_type == ValidationType.STYLE]
        
        for issue in style_issues:
            base_score -= issue.severity * 3
        
        return max(0, base_score)
    
    def _calculate_technical_score(self, content: str, issues: List[ValidationIssue]) -> float:
        """计算技术评分"""
        base_score = 100.0
        technical_issues = [issue for issue in issues if issue.validation_type == ValidationType.TECHNICAL]
        
        for issue in technical_issues:
            base_score -= issue.severity * 10
        
        return max(0, base_score)
    
    def _calculate_completeness_score(self, content: str, document_type: Optional[str], issues: List[ValidationIssue]) -> float:
        """计算完整性评分"""
        base_score = 100.0
        completeness_issues = [issue for issue in issues if issue.validation_type == ValidationType.COMPLETENESS]
        
        for issue in completeness_issues:
            base_score -= issue.severity * 7
        
        return max(0, base_score)
    
    def _calculate_consistency_score(self, content: str, issues: List[ValidationIssue]) -> float:
        """计算一致性评分"""
        base_score = 100.0
        consistency_issues = [issue for issue in issues if issue.validation_type == ValidationType.CONSISTENCY]
        
        for issue in consistency_issues:
            base_score -= issue.severity * 4
        
        return max(0, base_score)
    
    def _calculate_factual_score(self, content: str, issues: List[ValidationIssue]) -> float:
        """计算事实准确性评分"""
        base_score = 100.0
        factual_issues = [issue for issue in issues if issue.validation_type == ValidationType.FACTUAL]
        
        for issue in factual_issues:
            base_score -= issue.severity * 12
        
        return max(0, base_score)
    
    def _calculate_originality_score(self, content: str, issues: List[ValidationIssue]) -> float:
        """计算原创性评分"""
        base_score = 100.0
        originality_issues = [issue for issue in issues if issue.validation_type == ValidationType.ORIGINALITY]
        
        for issue in originality_issues:
            base_score -= issue.severity * 6
        
        return max(0, base_score)
    
    def _calculate_overall_score(self, quality_metrics: Dict[str, float], issues: List[ValidationIssue]) -> float:
        """计算总体评分"""
        if not quality_metrics:
            # 基础评分计算
            base_score = 100.0
            for issue in issues:
                base_score -= issue.severity * 5
            return max(0, base_score)
        
        # 加权平均各专项评分
        weights = {
            "syntax_score": 0.15,
            "semantic_score": 0.20,
            "style_score": 0.15,
            "technical_score": 0.20,
            "completeness_score": 0.15,
            "consistency_score": 0.10,
            "factual_score": 0.03,
            "originality_score": 0.02
        }
        
        total_score = 0.0
        total_weight = 0.0
        
        for metric_name, score in quality_metrics.items():
            weight = weights.get(metric_name, 0.1)
            total_score += score * weight
            total_weight += weight
        
        if total_weight > 0:
            return total_score / total_weight
        else:
            return 0.0
    
    def _generate_recommendations(self, issues: List[ValidationIssue], quality_metrics: Dict[str, float]) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        # 按问题类型分组
        issue_groups = {}
        for issue in issues:
            issue_type = issue.validation_type.value
            if issue_type not in issue_groups:
                issue_groups[issue_type] = []
            issue_groups[issue_type].append(issue)
        
        # 基于主要问题类型生成建议
        for issue_type, type_issues in issue_groups.items():
            if len(type_issues) >= 3:  # 如果某类问题较多
                severity_sum = sum(issue.severity for issue in type_issues)
                if severity_sum >= 10:
                    if issue_type == "technical":
                        recommendations.append("建议加强技术内容的准确性检查")
                    elif issue_type == "completeness":
                        recommendations.append("建议补充缺失的关键信息")
                    elif issue_type == "consistency":
                        recommendations.append("建议统一文档的格式和术语使用")
                    elif issue_type == "style":
                        recommendations.append("建议改善文档的写作风格")
        
        # 基于质量指标生成建议
        if quality_metrics:
            lowest_metric = min(quality_metrics.items(), key=lambda x: x[1])
            if lowest_metric[1] < 70:
                recommendations.append(f"重点关注{lowest_metric[0]}的改进")
        
        # 通用建议
        if len(issues) > 10:
            recommendations.append("内容存在较多问题，建议进行全面修订")
        
        if not recommendations:
            recommendations.append("内容质量良好，继续保持")
        
        return recommendations[:5]  # 最多返回5条建议
    
    def generate_validation_report(self, 
                                 title: str, 
                                 result: ValidationResult, 
                                 detailed: bool = False) -> str:
        """生成验证报告"""
        report = f"""内容验证报告
================

文档标题: {title}
验证时间: {result.validation_time.strftime('%Y-%m-%d %H:%M:%S')}
验证级别: {result.validation_level.value}
总体评分: {result.overall_score:.1f}/100
验证结果: {'✅ 通过' if result.is_valid else '❌ 未通过'}

质量指标:
"""
        
        for metric_name, score in result.quality_metrics.items():
            report += f"  {metric_name}: {score:.1f}/100\n"
        
        if result.issues:
            report += f"\n发现的问题: {len(result.issues)}个\n"
            
            # 按严重程度排序
            sorted_issues = sorted(result.issues, key=lambda x: x.severity, reverse=True)
            
            # 显示前10个问题
            for i, issue in enumerate(sorted_issues[:10], 1):
                report += f"\n{i}. {issue.description}\n"
                report += f"   类型: {issue.validation_type.value}\n"
                report += f"   严重程度: {issue.severity}/5\n"
                report += f"   位置: {issue.location}\n"
                if issue.suggestion:
                    report += f"   建议: {issue.suggestion}\n"
            
            if len(result.issues) > 10:
                report += f"\n... 还有 {len(result.issues) - 10} 个问题\n"
        
        if result.recommendations:
            report += f"\n改进建议:\n"
            for i, rec in enumerate(result.recommendations, 1):
                report += f"{i}. {rec}\n"
        
        report += f"\n内容哈希: {result.content_hash}\n"
        
        return report
    
    def validate_batch_content(self, 
                             documents: List[Dict[str, Any]], 
                             validation_level: Optional[ValidationLevel] = None) -> Dict[str, ValidationResult]:
        """批量验证内容"""
        if validation_level:
            original_level = self.validation_level
            self.validation_level = validation_level
        
        results = {}
        
        for doc in documents:
            title = doc.get("title", "Untitled")
            content = doc.get("content", "")
            doc_type = doc.get("document_type")
            references = doc.get("references", [])
            
            result = self.validate_content(title, content, doc_type, references)
            results[title] = result
        
        if validation_level:
            self.validation_level = original_level
        
        return results
    
    def generate_batch_validation_report(self, 
                                       batch_results: Dict[str, ValidationResult],
                                       output_file: Optional[str] = None) -> str:
        """生成批量验证报告"""
        total_docs = len(batch_results)
        valid_docs = sum(1 for result in batch_results.values() if result.is_valid)
        avg_score = sum(result.overall_score for result in batch_results.values()) / total_docs if total_docs > 0 else 0
        
        report = f"""批量内容验证报告
====================

验证文档总数: {total_docs}
通过验证: {valid_docs}
平均评分: {avg_score:.1f}/100
验证通过率: {valid_docs/total_docs*100:.1f}%

详细结果:
"""
        
        for title, result in batch_results.items():
            status = "✅ 通过" if result.is_valid else "❌ 未通过"
            report += f"\n{title}: {status} (评分: {result.overall_score:.1f})\n"
            report += f"  问题数: {len(result.issues)}\n"
            if result.issues:
                top_issue = max(result.issues, key=lambda x: x.severity)
                report += f"  主要问题: {top_issue.description}\n"
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report)
            logger.info(f"批量验证报告已保存: {output_file}")
        
        return report