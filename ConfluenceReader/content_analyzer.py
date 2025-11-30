#!/usr/bin/env python3
"""
内容分析和优化模块 - 分析和改进文档内容质量
"""

import re
import json
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
from collections import Counter
import math

logger = logging.getLogger(__name__)

class ContentIssueType(Enum):
    """内容问题类型"""
    GRAMMAR_ERROR = "grammar_error"
    SPELLING_ERROR = "spelling_error"
    INCONSISTENT_FORMAT = "inconsistent_format"
    UNCLEAR_EXPRESSION = "unclear_expression"
    REDUNDANT_CONTENT = "redundant_content"
    MISSING_INFORMATION = "missing_information"
    TECHNICAL_INACCURACY = "technical_inaccuracy"
    OUTDATED_INFORMATION = "outdated_information"
    BROKEN_LINK = "broken_link"
    POOR_STRUCTURE = "poor_structure"

class ContentQuality(Enum):
    """内容质量等级"""
    EXCELLENT = "excellent"      # 90-100分
    GOOD = "good"               # 70-89分
    FAIR = "fair"               # 50-69分
    POOR = "poor"               # 30-49分
    UNACCEPTABLE = "unacceptable"  # 0-29分

@dataclass
class ContentIssue:
    """内容问题"""
    issue_type: ContentIssueType
    description: str
    location: str  # 位置信息
    severity: int  # 1-5，严重程度
    suggestion: str  # 改进建议
    original_text: str = ""
    suggested_text: str = ""

@dataclass
class ContentMetrics:
    """内容指标"""
    word_count: int
    sentence_count: int
    paragraph_count: int
    avg_sentence_length: float
    avg_word_length: float
    readability_score: float
    technical_term_density: float
    heading_count: int
    list_count: int
    code_block_count: int
    link_count: int
    image_count: int
    table_count: int

@dataclass
class ContentAnalysis:
    """内容分析结果"""
    overall_score: float
    quality_level: ContentQuality
    metrics: ContentMetrics
    issues: List[ContentIssue]
    strengths: List[str]
    improvements: List[str]
    suggestions: List[str]
    technical_accuracy: float
    completeness_score: float
    consistency_score: float
    readability_score: float

class ContentAnalyzer:
    """内容分析器"""
    
    def __init__(self):
        # 技术术语词典
        self.technical_terms = {
            'api', 'rest', 'json', 'xml', 'http', 'https', 'oauth', 'jwt',
            'database', 'sql', 'nosql', 'cache', 'redis', 'mongodb', 'mysql',
            'docker', 'kubernetes', 'ci/cd', 'devops', 'microservice', 'architecture',
            'algorithm', 'function', 'class', 'interface', 'module', 'package',
            'variable', 'constant', 'loop', 'condition', 'exception', 'debug',
            'test', 'unit', 'integration', 'performance', 'security', 'scalability'
        }
        
        # 常见的拼写错误模式
        self.common_typos = {
            'teh': 'the', 'recieve': 'receive', 'seperate': 'separate',
            'definately': 'definitely', 'occured': 'occurred', 'publically': 'publicly'
        }
        
        # 中文技术术语
        self.chinese_tech_terms = {
            '接口', '数据库', '算法', '架构', '微服务', '容器', '缓存', '认证',
            '授权', '加密', '解密', '备份', '恢复', '监控', '日志', '配置'
        }
    
    def analyze_content(self, title: str, content: str, context: Dict[str, Any] = None) -> ContentAnalysis:
        """分析内容质量"""
        
        if context is None:
            context = {}
        
        # 计算基础指标
        metrics = self._calculate_metrics(title, content)
        
        # 检测问题
        issues = self._detect_issues(title, content, context)
        
        # 评估质量
        overall_score = self._calculate_overall_score(metrics, issues, content)
        quality_level = self._determine_quality_level(overall_score)
        
        # 识别优点
        strengths = self._identify_strengths(metrics, issues)
        
        # 生成改进建议
        improvements = self._generate_improvements(issues, metrics)
        
        # 生成具体建议
        suggestions = self._generate_suggestions(title, content, issues, metrics)
        
        # 计算专项评分
        technical_accuracy = self._assess_technical_accuracy(content)
        completeness_score = self._assess_completeness(content, context)
        consistency_score = self._assess_consistency(content)
        readability_score = self._assess_readability(content)
        
        return ContentAnalysis(
            overall_score=overall_score,
            quality_level=quality_level,
            metrics=metrics,
            issues=issues,
            strengths=strengths,
            improvements=improvements,
            suggestions=suggestions,
            technical_accuracy=technical_accuracy,
            completeness_score=completeness_score,
            consistency_score=consistency_score,
            readability_score=readability_score
        )
    
    def _calculate_metrics(self, title: str, content: str) -> ContentMetrics:
        """计算内容指标"""
        
        # 基础统计
        words = content.split()
        sentences = re.split(r'[。！？.!?]+', content)
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        word_count = len(words)
        sentence_count = len([s for s in sentences if s.strip()])
        paragraph_count = len(paragraphs)
        
        # 计算平均值
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
        avg_word_length = sum(len(word) for word in words) / word_count if word_count > 0 else 0
        
        # 可读性评分（基于Flesch Reading Ease的简单版本）
        readability_score = self._calculate_readability_score(content)
        
        # 技术术语密度
        technical_term_density = self._calculate_technical_term_density(content)
        
        # 结构元素统计
        heading_count = len(re.findall(r'^#{1,6}\s+', content, re.MULTILINE))
        list_count = len(re.findall(r'^\s*[-*+]\s+', content, re.MULTILINE))
        code_block_count = len(re.findall(r'```', content))
        link_count = len(re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content))
        image_count = len(re.findall(r'!\[([^\]]*)\]\(([^)]+)\)', content))
        table_count = len(re.findall(r'\|.*\|', content))
        
        return ContentMetrics(
            word_count=word_count,
            sentence_count=sentence_count,
            paragraph_count=paragraph_count,
            avg_sentence_length=avg_sentence_length,
            avg_word_length=avg_word_length,
            readability_score=readability_score,
            technical_term_density=technical_term_density,
            heading_count=heading_count,
            list_count=list_count,
            code_block_count=code_block_count,
            link_count=link_count,
            image_count=image_count,
            table_count=table_count
        )
    
    def _calculate_readability_score(self, content: str) -> float:
        """计算可读性评分"""
        # 简化的可读性评分算法
        sentences = re.split(r'[。！？.!?]+', content)
        words = content.split()
        
        if not sentences or not words:
            return 0.0
        
        avg_sentence_length = len(words) / len([s for s in sentences if s.strip()])
        
        # 评分逻辑：句子越短，可读性越好
        if avg_sentence_length <= 15:
            return 0.9
        elif avg_sentence_length <= 20:
            return 0.7
        elif avg_sentence_length <= 25:
            return 0.5
        else:
            return 0.3
    
    def _calculate_technical_term_density(self, content: str) -> float:
        """计算技术术语密度"""
        words = content.lower().split()
        if not words:
            return 0.0
        
        tech_term_count = sum(1 for word in words if word in self.technical_terms)
        return tech_term_count / len(words)
    
    def _detect_issues(self, title: str, content: str, context: Dict[str, Any]) -> List[ContentIssue]:
        """检测内容问题"""
        issues = []
        
        # 检查语法和拼写
        issues.extend(self._check_grammar_and_spelling(content))
        
        # 检查格式一致性
        issues.extend(self._check_format_consistency(content))
        
        # 检查表达清晰度
        issues.extend(self._check_clarity(content))
        
        # 检查冗余内容
        issues.extend(self._check_redundancy(content))
        
        # 检查缺失信息
        issues.extend(self._check_missing_information(title, content, context))
        
        # 检查技术准确性
        issues.extend(self._check_technical_accuracy(content))
        
        # 检查链接完整性
        issues.extend(self._check_links(content))
        
        # 检查结构问题
        issues.extend(self._check_structure(content))
        
        return issues
    
    def _check_grammar_and_spelling(self, content: str) -> List[ContentIssue]:
        """检查语法和拼写"""
        issues = []
        
        # 检查常见拼写错误
        for typo, correct in self.common_typos.items():
            if typo in content.lower():
                start_pos = content.lower().find(typo)
                original = content[start_pos:start_pos + len(typo)]
                
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.SPELLING_ERROR,
                    description=f"发现拼写错误: '{typo}'",
                    location=f"位置: {start_pos}",
                    severity=2,
                    suggestion=f"建议修改为: '{correct}'",
                    original_text=original,
                    suggested_text=correct
                ))
        
        # 检查中文拼写模式
        # 这里可以添加更复杂的中文拼写检查逻辑
        
        return issues
    
    def _check_format_consistency(self, content: str) -> List[ContentIssue]:
        """检查格式一致性"""
        issues = []
        
        # 检查标题格式一致性
        headings = re.findall(r'^#{1,6}\s+(.+)$', content, re.MULTILINE)
        
        if headings:
            # 检查标题是否都有标点符号或都没有
            has_punctuation = [bool(re.search(r'[。！？.!?]$', heading)) for heading in headings]
            
            if not all(has_punctuation) and any(has_punctuation):
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.INCONSISTENT_FORMAT,
                    description="标题格式不一致：有些标题有标点，有些没有",
                    location="标题部分",
                    severity=1,
                    suggestion="建议统一标题格式，要么都有标点，要么都没有"
                ))
        
        # 检查列表格式一致性
        list_items = re.findall(r'^\s*[-*+]\s+(.+)$', content, re.MULTILINE)
        
        if list_items:
            # 检查列表项是否都以句号结尾
            ends_with_period = [item.strip().endswith('。') or item.strip().endswith('.') for item in list_items]
            
            if not all(ends_with_period) and any(ends_with_period):
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.INCONSISTENT_FORMAT,
                    description="列表项格式不一致",
                    location="列表部分",
                    severity=1,
                    suggestion="建议统一列表项格式"
                ))
        
        return issues
    
    def _check_clarity(self, content: str) -> List[ContentIssue]:
        """检查表达清晰度"""
        issues = []
        
        # 检查模糊表达
        vague_expressions = [
            '可能', '也许', '大概', '差不多', '一般来说',
            '基本上', '通常', '往往', '经常', '有时候'
        ]
        
        for expr in vague_expressions:
            if expr in content:
                count = content.count(expr)
                if count > 3:  # 如果模糊表达出现太频繁
                    issues.append(ContentIssue(
                        issue_type=ContentIssueType.UNCLEAR_EXPRESSION,
                        description=f"发现过多模糊表达: '{expr}' 出现{count}次",
                        location="全文",
                        severity=2,
                        suggestion="建议使用更具体、明确的表达方式"
                    ))
        
        # 检查长句子
        sentences = re.split(r'[。！？.!?]+', content)
        for i, sentence in enumerate(sentences):
            if len(sentence) > 100:  # 超过100字符的句子
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.UNCLEAR_EXPRESSION,
                    description=f"发现长句子（{len(sentence)}字符）",
                    location=f"第{i+1}句",
                    severity=2,
                    suggestion="建议将长句拆分为多个短句，提高可读性"
                ))
        
        return issues
    
    def _check_redundancy(self, content: str) -> List[ContentIssue]:
        """检查冗余内容"""
        issues = []
        
        # 检查重复段落
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        paragraph_counts = Counter(paragraphs)
        
        for paragraph, count in paragraph_counts.items():
            if count > 1:
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.REDUNDANT_CONTENT,
                    description=f"发现重复段落",
                    location=f"重复{count}次",
                    severity=3,
                    suggestion="建议删除重复内容"
                ))
        
        # 检查重复词语
        words = content.lower().split()
        word_counts = Counter(words)
        
        for word, count in word_counts.items():
            if len(word) > 3 and count > 10:  # 长词重复过多
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.REDUNDANT_CONTENT,
                    description=f"词语'{word}'重复出现{count}次",
                    location="全文",
                    severity=1,
                    suggestion="建议使用同义词替换，避免重复"
                ))
        
        return issues
    
    def _check_missing_information(self, title: str, content: str, context: Dict[str, Any]) -> List[ContentIssue]:
        """检查缺失信息"""
        issues = []
        
        # 检查标题与内容的相关性
        title_keywords = set(title.lower().split())
        content_words = set(content.lower().split())
        
        # 如果标题中的关键词在内容中出现很少，可能内容不完整
        title_content_overlap = len(title_keywords.intersection(content_words)) / len(title_keywords) if title_keywords else 0
        
        if title_content_overlap < 0.3:
            issues.append(ContentIssue(
                issue_type=ContentIssueType.MISSING_INFORMATION,
                description="内容与标题相关性较低",
                location="全文",
                severity=3,
                suggestion="建议增加与标题相关的具体内容"
            ))
        
        # 检查技术文档的常见要素
        if self._is_technical_content(content):
            if '示例' not in content and 'example' not in content.lower():
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.MISSING_INFORMATION,
                    description="技术文档缺少示例代码",
                    location="全文",
                    severity=2,
                    suggestion="建议添加具体的代码示例"
                ))
            
            if '步骤' not in content and 'step' not in content.lower():
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.MISSING_INFORMATION,
                    description="技术文档缺少操作步骤",
                    location="全文",
                    severity=2,
                    suggestion="建议添加详细的操作步骤"
                ))
        
        return issues
    
    def _check_technical_accuracy(self, content: str) -> List[ContentIssue]:
        """检查技术准确性"""
        issues = []
        
        # 检查过时的技术术语
        outdated_terms = {
            'flash': '现代Web开发中Flash已被淘汰',
            'silverlight': 'Silverlight已被微软停止支持',
            'activex': 'ActiveX存在安全风险，不推荐使用'
        }
        
        for term, reason in outdated_terms.items():
            if term.lower() in content.lower():
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.OUTDATED_INFORMATION,
                    description=f"发现可能过时的技术术语: '{term}'",
                    location="全文",
                    severity=3,
                    suggestion=f"建议更新内容：{reason}"
                ))
        
        # 检查技术术语使用的一致性
        # 这里可以添加更复杂的技术准确性检查
        
        return issues
    
    def _check_links(self, content: str) -> List[ContentIssue]:
        """检查链接完整性"""
        issues = []
        
        # 查找所有链接
        links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)
        
        for link_text, link_url in links:
            # 检查链接格式
            if not link_url.startswith(('http://', 'https://', '/', '#')):
                issues.append(ContentIssue(
                    issue_type=ContentIssueType.BROKEN_LINK,
                    description=f"链接格式可能不正确: '{link_url}'",
                    location=f"链接: {link_text}",
                    severity=2,
                    suggestion="建议使用完整的URL格式"
                ))
        
        return issues
    
    def _check_structure(self, content: str) -> List[ContentIssue]:
        """检查结构问题"""
        issues = []
        
        # 检查标题层次
        headings = re.findall(r'^(#{1,6})\s+(.+)$', content, re.MULTILINE)
        
        if headings:
            # 检查标题层次是否连续
            levels = [len(level) for level, _ in headings]
            
            for i in range(1, len(levels)):
                if levels[i] > levels[i-1] + 1:
                    issues.append(ContentIssue(
                        issue_type=ContentIssueType.POOR_STRUCTURE,
                        description=f"标题层次不连续: 从H{levels[i-1]}跳到H{levels[i]}",
                        location=f"标题: {headings[i][1]}",
                        severity=1,
                        suggestion="建议使用连续的标题层次"
                    ))
        
        # 检查是否有足够的结构元素
        if len(headings) < 2 and len(content) > 1000:
            issues.append(ContentIssue(
                issue_type=ContentIssueType.POOR_STRUCTURE,
                description="长文档缺少足够的标题结构",
                location="全文",
                severity=2,
                suggestion="建议添加更多标题来组织内容"
            ))
        
        return issues
    
    def _calculate_overall_score(self, metrics: ContentMetrics, issues: List[ContentIssue], content: str) -> float:
        """计算整体评分"""
        score = 100.0
        
        # 基于指标扣分
        if metrics.word_count < 50:
            score -= 20
        elif metrics.word_count < 100:
            score -= 10
        
        if metrics.readability_score < 0.5:
            score -= 15
        
        if metrics.heading_count == 0 and metrics.word_count > 300:
            score -= 10
        
        # 基于问题扣分
        for issue in issues:
            severity_penalty = issue.severity * 3
            score -= severity_penalty
        
        return max(0, score)
    
    def _determine_quality_level(self, score: float) -> ContentQuality:
        """确定质量等级"""
        if score >= 90:
            return ContentQuality.EXCELLENT
        elif score >= 70:
            return ContentQuality.GOOD
        elif score >= 50:
            return ContentQuality.FAIR
        elif score >= 30:
            return ContentQuality.POOR
        else:
            return ContentQuality.UNACCEPTABLE
    
    def _identify_strengths(self, metrics: ContentMetrics, issues: List[ContentIssue]) -> List[str]:
        """识别优点"""
        strengths = []
        
        if metrics.readability_score >= 0.7:
            strengths.append("内容可读性良好")
        
        if metrics.technical_term_density >= 0.05:
            strengths.append("技术内容丰富")
        
        if metrics.code_block_count > 0:
            strengths.append("包含实用的代码示例")
        
        if metrics.link_count > 0:
            strengths.append("提供了相关参考资料")
        
        if len(issues) < 3:
            strengths.append("内容质量较高，问题较少")
        
        return strengths
    
    def _generate_improvements(self, issues: List[ContentIssue], metrics: ContentMetrics) -> List[str]:
        """生成改进建议"""
        improvements = []
        
        # 按问题类型分组
        issue_types = {}
        for issue in issues:
            issue_type = issue.issue_type
            if issue_type not in issue_types:
                issue_types[issue_type] = []
            issue_types[issue_type].append(issue)
        
        # 针对主要问题类型生成改进建议
        for issue_type, type_issues in issue_types.items():
            if len(type_issues) >= 3:  # 如果某类问题较多
                if issue_type == ContentIssueType.UNCLEAR_EXPRESSION:
                    improvements.append("建议改善表达清晰度，使用更具体明确的语言")
                elif issue_type == ContentIssueType.INCONSISTENT_FORMAT:
                    improvements.append("建议统一文档格式，保持风格一致性")
                elif issue_type == ContentIssueType.MISSING_INFORMATION:
                    improvements.append("建议补充缺失的关键信息")
                elif issue_type == ContentIssueType.POOR_STRUCTURE:
                    improvements.append("建议优化文档结构，添加更多标题和分段")
        
        # 基于指标的建议
        if metrics.word_count < 200:
            improvements.append("建议增加内容深度和详细程度")
        
        if metrics.code_block_count == 0 and metrics.technical_term_density > 0.1:
            improvements.append("建议添加代码示例来增强技术文档的实用性")
        
        return improvements
    
    def _generate_suggestions(self, title: str, content: str, issues: List[ContentIssue], metrics: ContentMetrics) -> List[str]:
        """生成具体建议"""
        suggestions = []
        
        # 基于具体问题的建议
        for issue in issues[:5]:  # 只针对前5个问题
            if issue.suggestion:
                suggestions.append(f"{issue.description}: {issue.suggestion}")
        
        # 通用建议
        if metrics.heading_count < 3:
            suggestions.append("建议添加更多标题来组织内容结构")
        
        if metrics.list_count == 0 and metrics.word_count > 300:
            suggestions.append("建议使用列表来呈现步骤或要点")
        
        if metrics.link_count == 0:
            suggestions.append("建议添加相关参考资料的链接")
        
        return suggestions
    
    def _assess_technical_accuracy(self, content: str) -> float:
        """评估技术准确性"""
        # 简化的技术准确性评估
        score = 1.0
        
        # 检查过时的技术术语
        outdated_terms = ['flash', 'silverlight', 'activex']
        for term in outdated_terms:
            if term.lower() in content.lower():
                score -= 0.2
        
        # 检查技术术语使用的一致性
        tech_terms_found = []
        for term in self.technical_terms:
            if term.lower() in content.lower():
                tech_terms_found.append(term)
        
        # 如果有技术术语，检查是否使用了正确的上下文
        if tech_terms_found:
            # 这里可以添加更复杂的技术准确性检查
            score = max(0.5, score)  # 最低0.5分，如果有技术内容
        
        return max(0, score)
    
    def _assess_completeness(self, content: str, context: Dict[str, Any]) -> float:
        """评估内容完整性"""
        score = 1.0
        
        # 基于文档类型的完整性检查
        doc_type = context.get('document_type', 'general')
        
        if doc_type == 'technical':
            if '示例' not in content and 'example' not in content.lower():
                score -= 0.3
            if '步骤' not in content and 'step' not in content.lower():
                score -= 0.2
        
        # 检查基本结构元素
        if len(content) > 500:
            if not re.search(r'#{1,6}\s+', content):
                score -= 0.2
            if not re.search(r'\n\n', content):
                score -= 0.1
        
        return max(0, score)
    
    def _assess_consistency(self, content: str) -> float:
        """评估内容一致性"""
        score = 1.0
        
        # 检查术语使用的一致性
        # 这里可以添加更复杂的术语一致性检查
        
        # 检查格式一致性
        headings = re.findall(r'^#{1,6}\s+(.+)$', content, re.MULTILINE)
        if headings:
            # 检查标题格式是否一致
            has_punctuation = [bool(re.search(r'[。！？.!?]$', heading)) for heading in headings]
            if not all(has_punctuation) and any(has_punctuation):
                score -= 0.1
        
        return max(0, score)
    
    def _assess_readability(self, content: str) -> float:
        """评估可读性"""
        # 基于之前计算的可读性评分
        return self._calculate_readability_score(content)
    
    def _is_technical_content(self, content: str) -> bool:
        """判断是否为技术内容"""
        content_lower = content.lower()
        tech_indicators = sum(1 for term in self.technical_terms if term in content_lower)
        return tech_indicators >= 3
    
    def optimize_content(self, content: str, analysis: ContentAnalysis) -> str:
        """优化内容"""
        optimized_content = content
        
        # 按严重程度排序问题
        sorted_issues = sorted(analysis.issues, key=lambda x: x.severity, reverse=True)
        
        # 应用修复建议
        for issue in sorted_issues[:10]:  # 只处理前10个最严重的问题
            if issue.suggested_text:
                try:
                    # 简单的替换（实际应用中可能需要更复杂的处理）
                    if issue.issue_type == ContentIssueType.SPELLING_ERROR:
                        pattern = re.compile(re.escape(issue.original_text), re.IGNORECASE)
                        optimized_content = pattern.sub(issue.suggested_text, optimized_content)
                except Exception as e:
                    logger.warning(f"应用修复建议失败: {e}")
                    continue
        
        return optimized_content
    
    def generate_content_summary(self, analysis: ContentAnalysis) -> str:
        """生成内容摘要"""
        summary = f"""内容质量分析报告

总体评分: {analysis.overall_score:.1f}/100
质量等级: {analysis.quality_level.value}

基础指标:
- 字数: {analysis.metrics.word_count}
- 句子数: {analysis.metrics.sentence_count}
- 段落数: {analysis.metrics.paragraph_count}
- 可读性评分: {analysis.metrics.readability_score:.2f}
- 技术术语密度: {analysis.metrics.technical_term_density:.3f}

专项评分:
- 技术准确性: {analysis.technical_accuracy:.2f}
- 完整性: {analysis.completeness_score:.2f}
- 一致性: {analysis.consistency_score:.2f}
- 可读性: {analysis.readability_score:.2f}

发现的问题: {len(analysis.issues)}个
主要优点: {len(analysis.strengths)}项
改进建议: {len(analysis.improvements)}条
"""
        
        if analysis.strengths:
            summary += "\n主要优点:\n"
            for strength in analysis.strengths[:3]:
                summary += f"- {strength}\n"
        
        if analysis.issues:
            summary += "\n主要问题:\n"
            for issue in sorted(analysis.issues, key=lambda x: x.severity, reverse=True)[:3]:
                summary += f"- {issue.description} (严重程度: {issue.severity}/5)\n"
        
        if analysis.improvements:
            summary += "\n改进建议:\n"
            for improvement in analysis.improvements[:3]:
                summary += f"- {improvement}\n"
        
        return summary