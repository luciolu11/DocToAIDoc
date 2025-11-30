import os
import json
import re
from typing import Dict, List, Optional
from datetime import datetime
from bs4 import BeautifulSoup
import markdown
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)

class ContentProcessor:
    """内容处理器，将Confluence内容转换为适合AI分析的格式"""
    
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        self.json_dir = os.path.join(output_dir, 'json')
        self.markdown_dir = os.path.join(output_dir, 'markdown')
        self.attachments_dir = os.path.join(output_dir, 'attachments')
        self.metadata_file = os.path.join(output_dir, 'metadata.json')
        
        # 创建输出目录
        for directory in [self.json_dir, self.markdown_dir, self.attachments_dir]:
            os.makedirs(directory, exist_ok=True)
    
    def process_page(self, page_data: Dict, include_attachments: bool = True) -> Dict:
        """处理单个页面"""
        try:
            # 保存原始JSON数据
            json_file = self._save_json_content(page_data)
            
            # 转换为Markdown格式
            markdown_content = self._convert_to_markdown(page_data)
            markdown_file = self._save_markdown_content(page_data['id'], page_data['title'], markdown_content)
            
            # 处理附件
            attachments_info = []
            if include_attachments and page_data.get('attachments'):
                attachments_info = self._process_attachments(page_data['id'], page_data['attachments'])
            
            # 生成元数据
            metadata = {
                'page_id': page_data['id'],
                'title': page_data['title'],
                'space_key': page_data.get('space_key', ''),
                'json_file': json_file,
                'markdown_file': markdown_file,
                'attachments': attachments_info,
                'processed_at': datetime.now().isoformat(),
                'word_count': len(markdown_content.split()),
                'content_hash': self._generate_content_hash(markdown_content)
            }
            
            return metadata
            
        except Exception as e:
            logger.error(f"处理页面失败 {page_data.get('id', 'unknown')}: {str(e)}")
            raise
    
    def _save_json_content(self, page_data: Dict) -> str:
        """保存原始JSON数据"""
        filename = f"page_{page_data['id']}.json"
        filepath = os.path.join(self.json_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(page_data, f, ensure_ascii=False, indent=2, default=str)
        
        return filepath
    
    def _convert_to_markdown(self, page_data: Dict) -> str:
        """将Confluence HTML内容转换为Markdown"""
        html_content = page_data.get('content', '')
        if not html_content:
            return ''
        
        # 使用BeautifulSoup解析HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 提取纯文本并保留基本格式
        markdown_content = self._html_to_markdown(soup)
        
        # 添加页面元数据
        header = self._generate_page_header(page_data)
        full_content = header + markdown_content
        
        return full_content
    
    def _html_to_markdown(self, soup: BeautifulSoup) -> str:
        """将HTML转换为Markdown格式"""
        # 处理标题
        for h1 in soup.find_all('h1'):
            h1.replace_with(f"# {h1.get_text()}\n\n")
        for h2 in soup.find_all('h2'):
            h2.replace_with(f"## {h2.get_text()}\n\n")
        for h3 in soup.find_all('h3'):
            h3.replace_with(f"### {h3.get_text()}\n\n")
        for h4 in soup.find_all('h4'):
            h4.replace_with(f"#### {h4.get_text()}\n\n")
        
        # 处理粗体和斜体
        for strong in soup.find_all(['strong', 'b']):
            strong.replace_with(f"**{strong.get_text()}**")
        for em in soup.find_all(['em', 'i']):
            em.replace_with(f"*{em.get_text()}*")
        
        # 处理链接
        for link in soup.find_all('a'):
            href = link.get('href', '')
            text = link.get_text()
            if href:
                link.replace_with(f"[{text}]({href})")
            else:
                link.replace_with(text)
        
        # 处理列表
        for ul in soup.find_all('ul'):
            items = []
            for li in ul.find_all('li'):
                items.append(f"- {li.get_text()}")
            ul.replace_with('\n'.join(items) + '\n\n')
        
        for ol in soup.find_all('ol'):
            items = []
            for i, li in enumerate(ol.find_all('li'), 1):
                items.append(f"{i}. {li.get_text()}")
            ol.replace_with('\n'.join(items) + '\n\n')
        
        # 处理表格
        for table in soup.find_all('table'):
            table_md = self._convert_table_to_markdown(table)
            table.replace_with(table_md + '\n\n')
        
        # 处理代码块
        for code in soup.find_all('code'):
            code.replace_with(f"`{code.get_text()}`")
        
        for pre in soup.find_all('pre'):
            pre.replace_with(f"```\n{pre.get_text()}\n```\n\n")
        
        # 清理多余的空行
        text = soup.get_text()
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text.strip()
    
    def _convert_table_to_markdown(self, table: BeautifulSoup) -> str:
        """将HTML表格转换为Markdown格式"""
        rows = []
        headers = []
        
        # 提取表头
        thead = table.find('thead')
        if thead:
            for th in thead.find_all('th'):
                headers.append(th.get_text().strip())
        else:
            # 如果没有thead，使用第一行作为表头
            first_row = table.find('tr')
            if first_row:
                for cell in first_row.find_all(['th', 'td']):
                    headers.append(cell.get_text().strip())
        
        # 提取数据行
        tbody = table.find('tbody') or table
        for row in tbody.find_all('tr'):
            if row == first_row and not thead:
                continue  # 跳过表头行
            
            cells = []
            for cell in row.find_all(['td', 'th']):
                cells.append(cell.get_text().strip())
            if cells:
                rows.append(cells)
        
        if not headers and not rows:
            return ""
        
        # 构建Markdown表格
        if not headers and rows:
            headers = [f"列{i+1}" for i in range(len(rows[0]))]
        
        table_md = []
        table_md.append('| ' + ' | '.join(headers) + ' |')
        table_md.append('| ' + ' | '.join(['---'] * len(headers)) + ' |')
        
        for row in rows:
            # 确保行长度与表头匹配
            if len(row) < len(headers):
                row.extend([''] * (len(headers) - len(row)))
            elif len(row) > len(headers):
                row = row[:len(headers)]
            
            table_md.append('| ' + ' | '.join(row) + ' |')
        
        return '\n'.join(table_md)
    
    def _generate_page_header(self, page_data: Dict) -> str:
        """生成页面头部信息"""
        header = []
        header.append(f"# {page_data['title']}\n")
        header.append("")
        header.append("## 页面信息")
        header.append(f"- **页面ID**: {page_data['id']}")
        header.append(f"- **空间**: {page_data.get('space_key', 'N/A')}")
        header.append(f"- **版本**: {page_data.get('version', 'N/A')}")
        header.append(f"- **创建时间**: {page_data.get('created_date', 'N/A')}")
        header.append(f"- **修改时间**: {page_data.get('modified_date', 'N/A')}")
        header.append(f"- **作者**: {page_data.get('author', 'N/A')}")
        
        if page_data.get('parent_id'):
            header.append(f"- **父页面ID**: {page_data['parent_id']}")
        
        header.append("")
        header.append("---")
        header.append("")
        
        return '\n'.join(header)
    
    def _save_markdown_content(self, page_id: str, title: str, content: str) -> str:
        """保存Markdown内容"""
        # 清理标题中的特殊字符
        safe_title = re.sub(r'[<>:"/\\|?*]', '_', title)
        filename = f"{page_id}_{safe_title[:50]}.md"
        filepath = os.path.join(self.markdown_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    def _process_attachments(self, page_id: str, attachments: List[Dict]) -> List[Dict]:
        """处理附件"""
        attachments_info = []
        
        for attachment in attachments:
            try:
                attachment_info = {
                    'id': attachment.get('id'),
                    'title': attachment.get('title', ''),
                    'filename': attachment.get('title', ''),
                    'media_type': attachment.get('metadata', {}).get('mediaType', ''),
                    'size': attachment.get('extensions', {}).get('fileSize', 0),
                    'download_path': ''
                }
                
                # 注意：这里需要实际的下载逻辑，需要API客户端支持
                attachments_info.append(attachment_info)
                
            except Exception as e:
                logger.warning(f"处理附件失败: {str(e)}")
                continue
        
        return attachments_info
    
    def _generate_content_hash(self, content: str) -> str:
        """生成内容哈希值"""
        import hashlib
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def update_metadata(self, page_metadata: Dict):
        """更新全局元数据文件"""
        try:
            # 读取现有元数据
            existing_metadata = {}
            if os.path.exists(self.metadata_file):
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    existing_metadata = json.load(f)
            
            # 更新元数据
            page_id = page_metadata['page_id']
            existing_metadata[page_id] = page_metadata
            
            # 保存更新后的元数据
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(existing_metadata, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logger.error(f"更新元数据失败: {str(e)}")
    
    def get_processed_pages(self) -> List[str]:
        """获取已处理的页面ID列表"""
        try:
            if os.path.exists(self.metadata_file):
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                return list(metadata.keys())
            return []
        except Exception as e:
            logger.error(f"读取元数据失败: {str(e)}")
            return []
    
    def is_page_updated(self, page_id: str, current_hash: str) -> bool:
        """检查页面是否已更新"""
        try:
            if os.path.exists(self.metadata_file):
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                if page_id in metadata:
                    stored_hash = metadata[page_id].get('content_hash', '')
                    return stored_hash != current_hash
            return True
        except Exception as e:
            logger.error(f"检查页面更新状态失败: {str(e)}")
            return True