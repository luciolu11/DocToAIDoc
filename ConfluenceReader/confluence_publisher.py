#!/usr/bin/env python3
"""
Confluence文档发布器 - 将生成的文档发布到Confluence
"""

import json
import re
from typing import Dict, Any, Optional, List
from pathlib import Path
from datetime import datetime
import logging

from document_generator import GeneratedDocument, DocumentType
from confluence_client import ConfluenceAPIClient, ConfluencePage

logger = logging.getLogger(__name__)

class ConfluenceDocumentPublisher:
    """Confluence文档发布器"""
    
    def __init__(self, api_client: ConfluenceAPIClient):
        self.api_client = api_client
    
    def convert_to_confluence_storage_format(self, markdown_content: str) -> str:
        """将Markdown转换为Confluence存储格式"""
        storage_format = markdown_content
        
        # 转换标题
        storage_format = re.sub(r'^# (.+)$', r'<h1>\1</h1>', storage_format, flags=re.MULTILINE)
        storage_format = re.sub(r'^## (.+)$', r'<h2>\1</h2>', storage_format, flags=re.MULTILINE)
        storage_format = re.sub(r'^### (.+)$', r'<h3>\1</h3>', storage_format, flags=re.MULTILINE)
        storage_format = re.sub(r'^#### (.+)$', r'<h4>\1</h4>', storage_format, flags=re.MULTILINE)
        storage_format = re.sub(r'^##### (.+)$', r'<h5>\1</h5>', storage_format, flags=re.MULTILINE)
        storage_format = re.sub(r'^###### (.+)$', r'<h6>\1</h6>', storage_format, flags=re.MULTILINE)
        
        # 转换粗体和斜体
        storage_format = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', storage_format)
        storage_format = re.sub(r'\*(.+?)\*', r'<em>\1</em>', storage_format)
        
        # 转换代码块
        storage_format = re.sub(r'```python\n(.*?)\n```', r'<ac:structured-macro ac:name="code" ac:schema-version="1"><ac:parameter ac:name="language">python</ac:parameter><ac:plain-text-body><![CDATA[\1]]></ac:plain-text-body></ac:structured-macro>', storage_format, flags=re.DOTALL)
        storage_format = re.sub(r'```(.*?)\n```', r'<ac:structured-macro ac:name="code" ac:schema-version="1"><ac:plain-text-body><![CDATA[\1]]></ac:plain-text-body></ac:structured-macro>', storage_format, flags=re.DOTALL)
        
        # 转换行内代码
        storage_format = re.sub(r'`(.+?)`', r'<code>\1</code>', storage_format)
        
        # 转换链接
        storage_format = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', storage_format)
        
        # 转换图片
        storage_format = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<ac:image ac:alt="\1"><ri:url ri:value="\2" /></ac:image>', storage_format)
        
        # 转换无序列表
        lines = storage_format.split('\n')
        in_list = False
        result_lines = []
        
        for line in lines:
            if re.match(r'^\s*[-*+]\s+', line):
                if not in_list:
                    result_lines.append('<ul>')
                    in_list = True
                content = re.sub(r'^\s*[-*+]\s+', '', line)
                result_lines.append(f'<li>{content}</li>')
            else:
                if in_list:
                    result_lines.append('</ul>')
                    in_list = False
                result_lines.append(line)
        
        if in_list:
            result_lines.append('</ul>')
        
        storage_format = '\n'.join(result_lines)
        
        # 转换有序列表
        lines = storage_format.split('\n')
        in_olist = False
        result_lines = []
        
        for line in lines:
            if re.match(r'^\s*\d+\.\s+', line):
                if not in_olist:
                    result_lines.append('<ol>')
                    in_olist = True
                content = re.sub(r'^\s*\d+\.\s+', '', line)
                result_lines.append(f'<li>{content}</li>')
            else:
                if in_olist:
                    result_lines.append('</ol>')
                    in_olist = False
                result_lines.append(line)
        
        if in_olist:
            result_lines.append('</ol>')
        
        storage_format = '\n'.join(result_lines)
        
        # 转换表格
        storage_format = self._convert_tables_to_storage_format(storage_format)
        
        # 转换引用
        lines = storage_format.split('\n')
        in_quote = False
        result_lines = []
        
        for line in lines:
            if line.startswith('> '):
                if not in_quote:
                    result_lines.append('<blockquote>')
                    in_quote = True
                content = line[2:]  # 移除 '> '
                result_lines.append(f'<p>{content}</p>')
            else:
                if in_quote:
                    result_lines.append('</blockquote>')
                    in_quote = False
                result_lines.append(line)
        
        if in_quote:
            result_lines.append('</blockquote>')
        
        storage_format = '\n'.join(result_lines)
        
        # 转换段落
        lines = storage_format.split('\n')
        result_lines = []
        
        for line in lines:
            if line.strip() and not line.startswith('<') and not line.startswith('>'):
                result_lines.append(f'<p>{line.strip()}</p>')
            else:
                result_lines.append(line)
        
        return '\n'.join(result_lines)
    
    def _convert_tables_to_storage_format(self, content: str) -> str:
        """转换表格为Confluence存储格式"""
        # 查找Markdown表格
        table_pattern = r'\n(.*?\|.*?\n.*?\|.*?\n(?:.*?\|.*?\n)*)'
        
        def replace_table(match):
            table_text = match.group(1)
            lines = [line.strip() for line in table_text.split('\n') if line.strip()]
            
            if len(lines) < 2:  # 至少需要表头和分隔符
                return match.group(0)
            
            # 解析表格
            rows = []
            header_row = None
            
            for line in lines:
                if '|' in line and '---' not in line and '===' not in line:
                    cells = [cell.strip() for cell in line.split('|') if cell.strip()]
                    if header_row is None:
                        header_row = cells
                    else:
                        rows.append(cells)
            
            if not header_row or not rows:
                return match.group(0)
            
            # 构建Confluence表格格式
            confluence_table = '<table>\n'
            
            # 添加表头
            confluence_table += '<tr>\n'
            for header in header_row:
                confluence_table += f'<th>{header}</th>\n'
            confluence_table += '</tr>\n'
            
            # 添加数据行
            for row in rows:
                confluence_table += '<tr>\n'
                for cell in row[:len(header_row)]:  # 确保单元格数量与表头一致
                    confluence_table += f'<td>{cell}</td>\n'
                confluence_table += '</tr>\n'
            
            confluence_table += '</table>'
            
            return '\n' + confluence_table
        
        return re.sub(table_pattern, replace_table, content)
    
    def create_confluence_page_data(self, document: GeneratedDocument) -> Dict[str, Any]:
        """创建Confluence页面数据"""
        # 转换内容为Confluence存储格式
        storage_format_content = self.convert_to_confluence_storage_format(document.content)
        
        # 创建页面数据
        page_data = {
            "type": "page",
            "title": document.title,
            "space": {
                "key": document.space_key
            },
            "body": {
                "storage": {
                    "value": storage_format_content,
                    "representation": "storage"
                }
            },
            "metadata": {
                "properties": {
                    "editor": {
                        "value": "v2"
                    }
                }
            }
        }
        
        # 添加父页面信息
        if document.parent_id:
            page_data["ancestors"] = [{"id": document.parent_id}]
        
        # 添加标签
        if document.tags:
            page_data["metadata"]["labels"] = []
            for tag in document.tags[:10]:  # Confluence限制最多10个标签
                page_data["metadata"]["labels"].append({
                    "prefix": "global",
                    "name": tag[:255]  # 标签名称长度限制
                })
        
        return page_data
    
    def publish_document(self, document: GeneratedDocument, 
                        update_existing: bool = True) -> Optional[str]:
        """发布文档到Confluence"""
        try:
            # 检查是否已存在同名页面
            existing_page = self.api_client.get_page_by_title(
                document.space_key, 
                document.title
            )
            
            if existing_page:
                if update_existing:
                    logger.info(f"更新现有页面: {document.title}")
                    return self._update_existing_page(existing_page.id, document)
                else:
                    logger.warning(f"页面已存在，跳过更新: {document.title}")
                    return existing_page.id
            
            # 创建新页面
            logger.info(f"创建新页面: {document.title}")
            return self._create_new_page(document)
            
        except Exception as e:
            logger.error(f"发布文档失败: {document.title} - {str(e)}")
            return None
    
    def _create_new_page(self, document: GeneratedDocument) -> Optional[str]:
        """创建新页面"""
        try:
            page_data = self.create_confluence_page_data(document)
            
            response = self.api_client._make_request('POST', '/content', data=page_data)
            page_id = response.get('id')
            
            if page_id:
                logger.info(f"成功创建页面: {document.title} (ID: {page_id})")
                
                # 如果有附件，添加页面评论
                if document.references:
                    self._add_page_comment(page_id, document.references)
                
                return page_id
            else:
                logger.error(f"创建页面失败，未返回页面ID: {document.title}")
                return None
                
        except Exception as e:
            logger.error(f"创建页面失败: {document.title} - {str(e)}")
            return None
    
    def _update_existing_page(self, page_id: str, document: GeneratedDocument) -> Optional[str]:
        """更新现有页面"""
        try:
            # 获取当前页面信息
            current_page = self.api_client.get_page_by_id(page_id)
            if not current_page:
                logger.error(f"无法获取页面信息: {page_id}")
                return None
            
            # 创建更新数据
            page_data = self.create_confluence_page_data(document)
            
            # 添加版本信息
            page_data["version"] = {
                "number": current_page.version + 1,
                "message": f"自动更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            }
            
            response = self.api_client._make_request('PUT', f'/content/{page_id}', data=page_data)
            
            if response.get('id'):
                logger.info(f"成功更新页面: {document.title} (ID: {page_id})")
                
                # 添加更新评论
                if document.references:
                    self._add_page_comment(page_id, document.references)
                
                return page_id
            else:
                logger.error(f"更新页面失败: {document.title}")
                return None
                
        except Exception as e:
            logger.error(f"更新页面失败: {document.title} - {str(e)}")
            return None
    
    def _add_page_comment(self, page_id: str, references: List[str]):
        """添加页面评论"""
        try:
            if not references:
                return
            
            comment_text = "📚 参考资料:\n" + "\n".join(f"- {ref}" for ref in references[:5])
            
            comment_data = {
                "type": "comment",
                "container": {
                    "id": page_id,
                    "type": "page",
                    "status": "current"
                },
                "body": {
                    "storage": {
                        "value": comment_text,
                        "representation": "storage"
                    }
                }
            }
            
            self.api_client._make_request('POST', f'/content/{page_id}/child/comment', data=comment_data)
            logger.info(f"成功添加页面评论: {page_id}")
            
        except Exception as e:
            logger.warning(f"添加页面评论失败: {page_id} - {str(e)}")
    
    def publish_batch_documents(self, documents: List[GeneratedDocument], 
                              space_key: str,
                              parent_page_id: Optional[str] = None) -> Dict[str, str]:
        """批量发布文档"""
        results = {}
        success_count = 0
        failure_count = 0
        
        logger.info(f"开始批量发布 {len(documents)} 个文档到空间 {space_key}")
        
        for i, document in enumerate(documents):
            try:
                # 设置空间键和父页面
                document.space_key = space_key
                if parent_page_id:
                    document.parent_id = parent_page_id
                
                # 发布文档
                page_id = self.publish_document(document)
                
                if page_id:
                    results[document.title] = {
                        "status": "success",
                        "page_id": page_id,
                        "url": f"{self.api_client.base_url}/pages/viewpage.action?pageId={page_id}"
                    }
                    success_count += 1
                    logger.info(f"[{i+1}/{len(documents)}] 成功发布: {document.title}")
                else:
                    results[document.title] = {
                        "status": "failed",
                        "error": "发布失败"
                    }
                    failure_count += 1
                    logger.error(f"[{i+1}/{len(documents)}] 发布失败: {document.title}")
                
            except Exception as e:
                results[document.title] = {
                    "status": "error",
                    "error": str(e)
                }
                failure_count += 1
                logger.error(f"[{i+1}/{len(documents)}] 发布错误: {document.title} - {str(e)}")
        
        # 生成批量发布报告
        summary = {
            "total_documents": len(documents),
            "successful": success_count,
            "failed": failure_count,
            "success_rate": success_count / len(documents) if documents else 0,
            "space_key": space_key,
            "parent_page_id": parent_page_id,
            "completion_time": datetime.now().isoformat()
        }
        
        logger.info(f"批量发布完成: 成功 {success_count}, 失败 {failure_count}, 成功率 {summary['success_rate']:.1%}")
        
        return {
            "summary": summary,
            "results": results
        }
    
    def create_document_hierarchy(self, documents: List[GeneratedDocument], 
                                hierarchy_config: Dict[str, Any]) -> List[GeneratedDocument]:
        """创建文档层次结构"""
        
        # 按文档类型分组
        doc_groups = {}
        for doc in documents:
            if doc.document_type not in doc_groups:
                doc_groups[doc.document_type] = []
            doc_groups[doc.document_type].append(doc)
        
        # 创建层次结构
        hierarchical_docs = []
        
        # 创建根文档（索引页）
        if hierarchy_config.get('create_index_page', True):
            index_doc = self._create_index_document(doc_groups, hierarchy_config)
            hierarchical_docs.append(index_doc)
        
        # 为每个文档类型创建分类页面
        for doc_type, type_docs in doc_groups.items():
            if len(type_docs) > 1 and hierarchy_config.get('create_type_index', True):
                # 创建类型索引页
                type_index_doc = self._create_type_index_document(doc_type, type_docs)
                hierarchical_docs.append(type_index_doc)
                
                # 设置子文档的父页面
                parent_id_placeholder = f"TYPE_INDEX_{doc_type.value}"
                for doc in type_docs:
                    doc.metadata['parent_placeholder'] = parent_id_placeholder
            
            hierarchical_docs.extend(type_docs)
        
        return hierarchical_docs
    
    def _create_index_document(self, doc_groups: Dict[DocumentType, List[GeneratedDocument]], 
                             hierarchy_config: Dict[str, Any]) -> GeneratedDocument:
        """创建索引文档"""
        space_key = hierarchy_config.get('space_key', 'GENERATED')
        
        content = f"""# 生成文档索引

本文档包含了自动生成的各类文档，基于现有Confluence内容智能生成。

## 文档统计

总文档数量: {sum(len(docs) for docs in doc_groups.values())}
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 按类型分类

"""
        
        for doc_type, type_docs in doc_groups.items():
            content += f"### {self._get_document_type_name(doc_type)}\n"
            content += f"文档数量: {len(type_docs)}\n\n"
            
            for doc in type_docs[:5]:  # 显示前5个文档
                content += f"- **{doc.title}** (质量评分: {doc.quality_score:.1f})\n"
            
            if len(type_docs) > 5:
                content += f"- ... 还有 {len(type_docs) - 5} 个文档\n"
            
            content += "\n"
        
        content += """
## 使用说明

1. 点击左侧导航查看具体文档
2. 文档按类型自动分类组织
3. 所有文档都基于现有内容智能生成
4. 建议定期更新以保持内容时效性

---
*本索引页面由Confluence文档生成器自动生成*
"""
        
        return GeneratedDocument(
            title=hierarchy_config.get('index_title', '生成文档索引'),
            content=content,
            document_type=DocumentType.KNOWLEDGE_BASE,
            space_key=space_key,
            tags=['自动生成', '索引', '文档集合'],
            metadata={
                'is_index_page': True,
                'total_documents': sum(len(docs) for docs in doc_groups.values()),
                'generation_timestamp': datetime.now().isoformat()
            }
        )
    
    def _create_type_index_document(self, doc_type: DocumentType, 
                                  documents: List[GeneratedDocument]) -> GeneratedDocument:
        """创建类型索引文档"""
        space_key = documents[0].space_key if documents else 'GENERATED'
        
        content = f"""# {self._get_document_type_name(doc_type)}

本分类包含 {len(documents)} 个相关文档，基于现有内容智能生成。

## 文档列表

"""
        
        # 按质量评分排序
        sorted_docs = sorted(documents, key=lambda x: x.quality_score, reverse=True)
        
        for i, doc in enumerate(sorted_docs, 1):
            content += f"### {i}. {doc.title}\n"
            content += f"质量评分: {doc.quality_score:.1f}/1.0\n"
            
            if doc.tags:
                content += f"标签: {', '.join(doc.tags)}\n"
            
            # 添加内容摘要
            content_words = doc.content.split()
            if len(content_words) > 50:
                summary = ' '.join(content_words[:50]) + "..."
                content += f"内容摘要: {summary}\n"
            
            content += "\n"
        
        content += f"""
## 生成信息

- 文档类型: {self._get_document_type_name(doc_type)}
- 生成数量: {len(documents)}
- 平均质量: {sum(doc.quality_score for doc in documents) / len(documents):.2f}
- 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---
*本分类索引由Confluence文档生成器自动生成*
"""
        
        return GeneratedDocument(
            title=f"{self._get_document_type_name(doc_type)} - 分类索引",
            content=content,
            document_type=DocumentType.KNOWLEDGE_BASE,
            space_key=space_key,
            tags=['自动生成', '分类索引', doc_type.value],
            metadata={
                'is_type_index': True,
                'document_type': doc_type.value,
                'document_count': len(documents),
                'generation_timestamp': datetime.now().isoformat()
            }
        )
    
    def _get_document_type_name(self, doc_type: DocumentType) -> str:
        """获取文档类型的显示名称"""
        type_names = {
            DocumentType.TECHNICAL_GUIDE: "技术指南",
            DocumentType.API_DOCUMENTATION: "API文档",
            DocumentType.USER_MANUAL: "用户手册",
            DocumentType.TROUBLESHOOTING: "故障排除",
            DocumentType.BEST_PRACTICES: "最佳实践",
            DocumentType.MEETING_NOTES: "会议记录",
            DocumentType.PROJECT_PLAN: "项目计划",
            DocumentType.KNOWLEDGE_BASE: "知识库"
        }
        return type_names.get(doc_type, doc_type.value)