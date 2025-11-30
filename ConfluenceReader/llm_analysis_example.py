#!/usr/bin/env python3
"""
大模型分析示例 - 展示如何使用下载的Confluence内容进行AI分析
"""

import json
import pandas as pd
from pathlib import Path
import re
from typing import List, Dict, Any

class LLMAnalysisExample:
    """大模型分析示例类"""
    
    def __init__(self, data_dir: str = "./confluence_data"):
        self.data_dir = Path(data_dir)
        self.markdown_dir = self.data_dir / "markdown"
        self.json_dir = self.data_dir / "json"
        self.metadata_file = self.data_dir / "metadata.json"
    
    def load_content_for_llm(self, max_pages: int = 10) -> List[Dict[str, Any]]:
        """加载适合大模型分析的内容"""
        contents = []
        
        # 读取元数据
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            # 获取前max_pages个页面
            page_ids = list(metadata.keys())[:max_pages]
            
            for page_id in page_ids:
                page_info = metadata[page_id]
                
                # 优先读取Markdown内容
                markdown_file = page_info.get('markdown_file', '')
                if markdown_file and Path(markdown_file).exists():
                    with open(markdown_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                else:
                    # 如果没有Markdown，读取JSON中的内容
                    json_file = self.json_dir / f"page_{page_id}.json"
                    if json_file.exists():
                        with open(json_file, 'r', encoding='utf-8') as f:
                            json_data = json.load(f)
                            content = json_data.get('content', '')
                    else:
                        continue
                
                # 清理和准备内容
                clean_content = self._prepare_content_for_llm(content)
                
                contents.append({
                    'page_id': page_id,
                    'title': page_info.get('title', ''),
                    'space_key': page_info.get('space_key', ''),
                    'word_count': page_info.get('word_count', 0),
                    'content': clean_content,
                    'metadata': {
                        'attachments': len(page_info.get('attachments', [])),
                        'processed_at': page_info.get('processed_at', '')
                    }
                })
        
        return contents
    
    def _prepare_content_for_llm(self, content: str) -> str:
        """清理和准备内容供大模型分析"""
        # 移除多余的空白字符
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = re.sub(r'[ \t]+', ' ', content)
        
        # 限制内容长度（可以根据需要调整）
        max_length = 8000  # 字符数限制
        if len(content) > max_length:
            content = content[:max_length] + "\n\n[内容已截断]"
        
        return content.strip()
    
    def create_llm_prompts(self, pages: List[Dict[str, Any]]) -> List[str]:
        """创建适合大模型的提示词"""
        prompts = []
        
        for page in pages:
            # 基础分析提示词
            base_prompt = f"""
请分析以下Confluence页面的内容，并提供详细的分析结果：

页面标题: {page['title']}
空间: {page['space_key']}
页面ID: {page['page_id']}
字数: {page['word_count']}

页面内容:
{page['content']}

请提供以下分析：
1. 内容摘要（100字以内）
2. 主要主题和关键词
3. 内容类型（技术文档、说明文档、会议记录等）
4. 潜在的知识点和洞察
5. 与其他页面可能的关联性
"""
            prompts.append(base_prompt)
            
            # 技术文档分析提示词
            if self._is_technical_content(page['content']):
                tech_prompt = f"""
作为技术专家，请深度分析以下技术文档：

文档标题: {page['title']}

内容:
{page['content'][:2000]}  # 技术文档通常较长，限制长度

请提供：
1. 技术架构和组件分析
2. API接口说明（如果有）
3. 实现细节和最佳实践
4. 可能的改进建议
5. 相关的技术栈和工具
"""
                prompts.append(tech_prompt)
            
            # 知识提取提示词
            knowledge_prompt = f"""
从以下Confluence页面中提取结构化知识：

标题: {page['title']}
内容:
{page['content'][:1500]}

请提取：
1. 关键事实和概念
2. 流程和步骤
3. 决策点和判断条件
4. 重要的日期和数字
5. 相关的人员和团队
"""
            prompts.append(knowledge_prompt)
        
        return prompts
    
    def _is_technical_content(self, content: str) -> bool:
        """判断是否为技术内容"""
        technical_keywords = [
            'API', '代码', '函数', '类', '接口', '数据库', '算法',
            '架构', '配置', '部署', '测试', '版本', '依赖'
        ]
        
        content_lower = content.lower()
        return any(keyword.lower() in content_lower for keyword in technical_keywords)
    
    def create_batch_analysis_data(self, pages: List[Dict[str, Any]]) -> str:
        """创建批量分析的数据格式"""
        batch_data = {
            "analysis_type": "confluence_content_batch",
            "total_pages": len(pages),
            "pages": []
        }
        
        for page in pages:
            page_data = {
                "id": page['page_id'],
                "title": page['title'],
                "space": page['space_key'],
                "metrics": {
                    "word_count": page['word_count'],
                    "attachment_count": page['metadata']['attachments']
                },
                "content": page['content'][:2000],  # 限制每个页面的内容长度
                "analysis_focus": self._determine_analysis_focus(page)
            }
            batch_data["pages"].append(page_data)
        
        return json.dumps(batch_data, ensure_ascii=False, indent=2)
    
    def _determine_analysis_focus(self, page: Dict[str, Any]) -> List[str]:
        """确定分析重点"""
        focus_areas = []
        content = page['content'].lower()
        title = page['title'].lower()
        
        if 'api' in content or '接口' in content:
            focus_areas.append("api_documentation")
        
        if '流程' in content or '步骤' in content:
            focus_areas.append("process_documentation")
        
        if '配置' in content or '设置' in content:
            focus_areas.append("configuration_guide")
        
        if '问题' in content or '解决' in content:
            focus_areas.append("troubleshooting")
        
        if '会议' in title or '讨论' in content:
            focus_areas.append("meeting_notes")
        
        if not focus_areas:
            focus_areas.append("general_documentation")
        
        return focus_areas
    
    def generate_embedding_input(self, pages: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """生成用于嵌入模型的输入"""
        embeddings_input = []
        
        for page in pages:
            # 创建适合嵌入的文本块
            text_chunks = self._chunk_text_for_embedding(page['content'])
            
            for i, chunk in enumerate(text_chunks):
                embedding_data = {
                    "text_id": f"{page['page_id']}_chunk_{i}",
                    "title": page['title'],
                    "space": page['space_key'],
                    "text": chunk,
                    "metadata": {
                        "page_id": page['page_id'],
                        "chunk_index": i,
                        "total_chunks": len(text_chunks),
                        "word_count": len(chunk.split())
                    }
                }
                embeddings_input.append(embedding_data)
        
        return embeddings_input
    
    def _chunk_text_for_embedding(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """将文本分块用于嵌入"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk = ' '.join(chunk_words)
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
    
    def create_qa_training_data(self, pages: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """创建问答训练数据"""
        qa_data = []
        
        for page in pages:
            # 基于内容生成问答对
            qa_pairs = self._generate_qa_pairs(page)
            qa_data.extend(qa_pairs)
        
        return qa_data
    
    def _generate_qa_pairs(self, page: Dict[str, Any]) -> List[Dict[str, str]]:
        """生成问答对"""
        qa_pairs = []
        
        # 基础问答
        qa_pairs.append({
            "question": f"页面'{page['title']}'的主要内容是什么？",
            "answer": page['content'][:300] + "..." if len(page['content']) > 300 else page['content'],
            "context": page['title'],
            "page_id": page['page_id']
        })
        
        # 基于标题的问答
        qa_pairs.append({
            "question": f"'{page['title']}'属于哪个空间？",
            "answer": page['space_key'],
            "context": page['title'],
            "page_id": page['page_id']
        })
        
        # 如果内容较长，提取更多问答
        if len(page['content']) > 500:
            # 提取关键词汇
            key_terms = self._extract_key_terms(page['content'])
            
            for term in key_terms[:3]:  # 限制术语数量
                qa_pairs.append({
                    "question": f"在'{page['title']}'中，'{term}'指的是什么？",
                    "answer": f"在页面'{page['title']}'的上下文中，'{term}'是一个关键概念。",
                    "context": page['title'],
                    "page_id": page['page_id']
                })
        
        return qa_pairs
    
    def _extract_key_terms(self, text: str) -> List[str]:
        """提取关键术语"""
        # 简单的关键词提取（可以根据需要改进）
        words = re.findall(r'\b[A-Z][a-z]+(?:[A-Z][a-z]+)*\b', text)  # 驼峰命名
        words.extend(re.findall(r'"([^"]{3,20})"', text))  # 引号中的术语
        words.extend(re.findall(r'`([^`]{3,20})`', text))  # 代码中的术语
        
        # 过滤和去重
        key_terms = []
        seen = set()
        
        for word in words:
            if len(word) > 2 and word.lower() not in seen:
                key_terms.append(word)
                seen.add(word.lower())
        
        return key_terms[:10]  # 返回前10个

def demonstrate_llm_usage():
    """演示如何使用内容进行大模型分析"""
    print("=== 大模型分析示例 ===\n")
    
    # 创建示例数据（实际使用时替换为真实数据）
    example = LLMAnalysisExample()
    
    # 模拟一些页面数据
    sample_pages = [
        {
            'page_id': '12345',
            'title': 'API开发指南',
            'space_key': 'DEV',
            'word_count': 1500,
            'content': '''
# API开发指南

## 概述
本文档描述了公司API的设计原则和最佳实践。

## 认证方式
使用OAuth 2.0进行身份验证，支持Bearer Token。

## 接口规范
所有API遵循RESTful设计原则，使用JSON格式。

## 错误处理
统一使用HTTP状态码表示不同的错误情况。
            ''',
            'metadata': {'attachments': 2, 'processed_at': '2024-01-15T10:00:00Z'}
        },
        {
            'page_id': '67890',
            'title': '系统架构设计',
            'space_key': 'ARCH',
            'word_count': 2000,
            'content': '''
# 系统架构设计

## 微服务架构
系统采用微服务架构，包含用户服务、订单服务、支付服务等。

## 技术栈
- 后端：Spring Boot, MySQL, Redis
- 前端：React, TypeScript
- 部署：Docker, Kubernetes

## 数据库设计
使用分库分表策略，支持高并发访问。
            ''',
            'metadata': {'attachments': 1, 'processed_at': '2024-01-16T14:30:00Z'}
        }
    ]
    
    print("1. 创建大模型分析提示词：")
    prompts = example.create_llm_prompts(sample_pages)
    for i, prompt in enumerate(prompts[:3], 1):  # 显示前3个
        print(f"\n提示词 {i}:")
        print(prompt[:200] + "..." if len(prompt) > 200 else prompt)
    
    print("\n\n2. 批量分析数据格式：")
    batch_data = example.create_batch_analysis_data(sample_pages)
    print(batch_data[:500] + "..." if len(batch_data) > 500 else batch_data)
    
    print("\n\n3. 嵌入模型输入示例：")
    embeddings = example.generate_embedding_input(sample_pages)
    for embedding in embeddings[:2]:  # 显示前2个
        print(f"\n嵌入输入: {embedding['text_id']}")
        print(f"文本内容: {embedding['text'][:100]}...")
    
    print("\n\n4. 问答训练数据示例：")
    qa_data = example.create_qa_training_data(sample_pages)
    for qa in qa_data[:3]:  # 显示前3个问答对
        print(f"\n问题: {qa['question']}")
        print(f"答案: {qa['answer']}")
    
    print("\n\n=== 使用建议 ===")
    print("""
对于大模型分析，建议：

1. **内容预处理**：
   - 使用Markdown格式，结构清晰
   - 控制单次输入长度（4000-8000字符）
   - 按主题或空间分组处理

2. **提示词设计**：
   - 明确分析目标和输出格式
   - 提供上下文信息和背景
   - 指定输出结构和详细程度

3. **批量处理**：
   - 使用并发处理提高效率
   - 实现错误处理和重试机制
   - 保存中间结果避免重复处理

4. **结果存储**：
   - 结构化保存分析结果
   - 建立索引便于后续查询
   - 定期备份重要分析结果
""")

if __name__ == '__main__':
    demonstrate_llm_usage()