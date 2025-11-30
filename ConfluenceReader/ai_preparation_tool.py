#!/usr/bin/env python3
"""
AI分析准备工具 - 将下载的Confluence内容整理成适合AI分析的格式
"""

import os
import json
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional
import click
from tqdm import tqdm
import logging

logger = logging.getLogger(__name__)

class AIPreparationTool:
    """AI分析准备工具"""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.json_dir = self.data_dir / 'json'
        self.markdown_dir = self.data_dir / 'markdown'
        self.metadata_file = self.data_dir / 'metadata.json'
        
    def create_analysis_dataset(self, output_file: str = "confluence_dataset.csv"):
        """创建AI分析数据集"""
        logger.info("开始创建AI分析数据集")
        
        # 加载元数据
        metadata = self._load_metadata()
        if not metadata:
            logger.error("没有找到元数据文件")
            return
        
        # 收集所有页面的内容
        dataset = []
        
        for page_id, page_info in tqdm(metadata.items(), desc="处理页面"):
            try:
                # 读取Markdown内容
                markdown_file = page_info.get('markdown_file', '')
                if markdown_file and os.path.exists(markdown_file):
                    with open(markdown_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                else:
                    # 如果没有Markdown，尝试读取JSON
                    json_file = page_info.get('json_file', '')
                    if json_file and os.path.exists(json_file):
                        with open(json_file, 'r', encoding='utf-8') as f:
                            json_data = json.load(f)
                            content = json_data.get('content', '')
                    else:
                        continue
                
                # 提取内容特征
                content_features = self._extract_content_features(content)
                
                # 构建数据记录
                record = {
                    'page_id': page_id,
                    'title': page_info.get('title', ''),
                    'space_key': page_info.get('space_key', ''),
                    'content': content,
                    'word_count': page_info.get('word_count', 0),
                    'attachment_count': len(page_info.get('attachments', [])),
                    'processed_at': page_info.get('processed_at', ''),
                    **content_features
                }
                
                dataset.append(record)
                
            except Exception as e:
                logger.warning(f"处理页面 {page_id} 失败: {str(e)}")
                continue
        
        if not dataset:
            logger.error("没有可用的页面数据")
            return
        
        # 创建DataFrame
        df = pd.DataFrame(dataset)
        
        # 保存数据集
        output_path = self.data_dir / output_file
        df.to_csv(output_path, index=False, encoding='utf-8')
        
        logger.info(f"数据集创建完成: {output_path}")
        logger.info(f"共包含 {len(df)} 个页面，总字数: {df['word_count'].sum():,}")
        
        return df
    
    def create_knowledge_base(self, output_dir: str = "knowledge_base"):
        """创建知识库，按空间和主题组织内容"""
        logger.info("开始创建知识库")
        
        output_path = self.data_dir / output_dir
        output_path.mkdir(exist_ok=True)
        
        # 加载元数据
        metadata = self._load_metadata()
        if not metadata:
            logger.error("没有找到元数据文件")
            return
        
        # 按空间分组
        spaces = {}
        for page_id, page_info in metadata.items():
            space_key = page_info.get('space_key', 'unknown')
            if space_key not in spaces:
                spaces[space_key] = []
            spaces[space_key].append(page_info)
        
        # 为每个空间创建知识库文件
        for space_key, pages in spaces.items():
            space_kb = self._create_space_knowledge_base(space_key, pages)
            
            # 保存空间知识库
            space_file = output_path / f"{space_key}_knowledge_base.json"
            with open(space_file, 'w', encoding='utf-8') as f:
                json.dump(space_kb, f, ensure_ascii=False, indent=2)
            
            logger.info(f"空间 {space_key} 知识库创建完成: {len(pages)} 个页面")
        
        logger.info(f"知识库创建完成，共处理 {len(spaces)} 个空间")
        
    def create_summary_report(self, output_file: str = "content_summary.json"):
        """创建内容摘要报告"""
        logger.info("开始创建内容摘要报告")
        
        # 加载元数据
        metadata = self._load_metadata()
        if not metadata:
            logger.error("没有找到元数据文件")
            return
        
        # 统计分析
        total_pages = len(metadata)
        total_words = sum(info.get('word_count', 0) for info in metadata.values())
        total_attachments = sum(len(info.get('attachments', [])) for info in metadata.values())
        
        # 按空间统计
        space_stats = {}
        for page_info in metadata.values():
            space_key = page_info.get('space_key', 'unknown')
            if space_key not in space_stats:
                space_stats[space_key] = {
                    'pages': 0,
                    'words': 0,
                    'attachments': 0
                }
            
            space_stats[space_key]['pages'] += 1
            space_stats[space_key]['words'] += page_info.get('word_count', 0)
            space_stats[space_key]['attachments'] += len(page_info.get('attachments', []))
        
        # 内容特征分析
        content_features = self._analyze_content_features(metadata)
        
        # 构建摘要报告
        summary = {
            'overview': {
                'total_pages': total_pages,
                'total_words': total_words,
                'total_attachments': total_attachments,
                'spaces_count': len(space_stats),
                'analysis_date': pd.Timestamp.now().isoformat()
            },
            'space_statistics': space_stats,
            'content_features': content_features,
            'top_pages': self._get_top_pages(metadata, top_n=10),
            'recent_pages': self._get_recent_pages(metadata, days=30)
        }
        
        # 保存摘要报告
        output_path = self.data_dir / output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        logger.info(f"内容摘要报告创建完成: {output_path}")
        
        # 打印摘要信息
        self._print_summary(summary)
        
        return summary
    
    def _load_metadata(self) -> Dict:
        """加载元数据"""
        if not self.metadata_file.exists():
            return {}
        
        try:
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载元数据失败: {str(e)}")
            return {}
    
    def _extract_content_features(self, content: str) -> Dict:
        """提取内容特征"""
        if not content:
            return {
                'has_code': False,
                'has_tables': False,
                'has_images': False,
                'has_links': False,
                'heading_count': 0,
                'list_count': 0,
                'code_block_count': 0,
                'table_count': 0
            }
        
        # 简单的特征提取
        features = {
            'has_code': '```' in content or '`' in content,
            'has_tables': '|' in content and '-' in content,
            'has_images': '![' in content or 'image' in content.lower(),
            'has_links': '](' in content or 'http' in content,
            'heading_count': content.count('#'),
            'list_count': content.count('- ') + content.count('* ') + content.count('1.'),
            'code_block_count': content.count('```'),
            'table_count': content.count('|') // 3  # 粗略估计
        }
        
        return features
    
    def _create_space_knowledge_base(self, space_key: str, pages: List[Dict]) -> Dict:
        """为特定空间创建知识库"""
        space_kb = {
            'space_key': space_key,
            'pages_count': len(pages),
            'pages': []
        }
        
        for page_info in pages:
            try:
                # 读取内容
                content = ""
                markdown_file = page_info.get('markdown_file', '')
                if markdown_file and os.path.exists(markdown_file):
                    with open(markdown_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                
                # 构建页面知识条目
                page_kb = {
                    'page_id': page_info['page_id'],
                    'title': page_info['title'],
                    'word_count': page_info.get('word_count', 0),
                    'attachments': page_info.get('attachments', []),
                    'content_summary': content[:500] + "..." if len(content) > 500 else content,
                    'content_features': self._extract_content_features(content)
                }
                
                space_kb['pages'].append(page_kb)
                
            except Exception as e:
                logger.warning(f"处理页面 {page_info.get('page_id')} 失败: {str(e)}")
                continue
        
        return space_kb
    
    def _analyze_content_features(self, metadata: Dict) -> Dict:
        """分析内容特征"""
        features_summary = {
            'pages_with_code': 0,
            'pages_with_tables': 0,
            'pages_with_images': 0,
            'pages_with_links': 0,
            'avg_heading_count': 0,
            'avg_list_count': 0
        }
        
        total_features = 0
        
        for page_info in metadata.values():
            # 读取内容以分析特征
            content = ""
            markdown_file = page_info.get('markdown_file', '')
            if markdown_file and os.path.exists(markdown_file):
                with open(markdown_file, 'r', encoding='utf-8') as f:
                    content = f.read()
            
            if content:
                features = self._extract_content_features(content)
                
                if features['has_code']:
                    features_summary['pages_with_code'] += 1
                if features['has_tables']:
                    features_summary['pages_with_tables'] += 1
                if features['has_images']:
                    features_summary['pages_with_images'] += 1
                if features['has_links']:
                    features_summary['pages_with_links'] += 1
                
                features_summary['avg_heading_count'] += features['heading_count']
                features_summary['avg_list_count'] += features['list_count']
                total_features += 1
        
        if total_features > 0:
            features_summary['avg_heading_count'] /= total_features
            features_summary['avg_list_count'] /= total_features
        
        return features_summary
    
    def _get_top_pages(self, metadata: Dict, top_n: int = 10) -> List[Dict]:
        """获取字数最多的页面"""
        pages = []
        for page_id, page_info in metadata.items():
            pages.append({
                'page_id': page_id,
                'title': page_info.get('title', ''),
                'space_key': page_info.get('space_key', ''),
                'word_count': page_info.get('word_count', 0)
            })
        
        pages.sort(key=lambda x: x['word_count'], reverse=True)
        return pages[:top_n]
    
    def _get_recent_pages(self, metadata: Dict, days: int = 30) -> List[Dict]:
        """获取最近处理的页面"""
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_pages = []
        
        for page_id, page_info in metadata.items():
            try:
                processed_at = page_info.get('processed_at', '')
                if processed_at:
                    processed_date = datetime.fromisoformat(processed_at.replace('Z', '+00:00'))
                    if processed_date >= cutoff_date:
                        recent_pages.append({
                            'page_id': page_id,
                            'title': page_info.get('title', ''),
                            'space_key': page_info.get('space_key', ''),
                            'processed_at': processed_at
                        })
            except Exception as e:
                logger.warning(f"处理日期失败: {str(e)}")
                continue
        
        return recent_pages
    
    def _print_summary(self, summary: Dict):
        """打印摘要信息"""
        overview = summary['overview']
        
        print(f"\n{'='*60}")
        print("内容摘要报告")
        print(f"{'='*60}")
        print(f"总页面数: {overview['total_pages']:,}")
        print(f"总字数: {overview['total_words']:,}")
        print(f"总附件数: {overview['total_attachments']:,}")
        print(f"空间数: {overview['spaces_count']}")
        print(f"分析日期: {overview['analysis_date']}")
        
        print(f"\n空间统计:")
        for space_key, stats in summary['space_statistics'].items():
            print(f"  {space_key}: {stats['pages']} 页面, {stats['words']:,} 字, {stats['attachments']} 附件")
        
        print(f"\n内容特征:")
        features = summary['content_features']
        print(f"  包含代码的页面: {features['pages_with_code']}")
        print(f"  包含表格的页面: {features['pages_with_tables']}")
        print(f"  包含图片的页面: {features['pages_with_images']}")
        print(f"  包含链接的页面: {features['pages_with_links']}")
        print(f"  平均标题数: {features['avg_heading_count']:.1f}")
        print(f"  平均列表数: {features['avg_list_count']:.1f}")
        
        print(f"\n热门页面 (字数最多):")
        for i, page in enumerate(summary['top_pages'][:5], 1):
            print(f"  {i}. {page['title']} ({page['word_count']:,} 字)")

@click.group()
def cli():
    """AI分析准备工具"""
    pass

@cli.command()
@click.option('--data-dir', '-d', default='./confluence_data', help='数据目录')
@click.option('--output', '-o', default='confluence_dataset.csv', help='输出文件名')
def dataset(data_dir, output):
    """创建AI分析数据集"""
    tool = AIPreparationTool(data_dir)
    tool.create_analysis_dataset(output)

@cli.command()
@click.option('--data-dir', '-d', default='./confluence_data', help='数据目录')
@click.option('--output-dir', '-o', default='knowledge_base', help='输出目录名')
def knowledge_base(data_dir, output_dir):
    """创建知识库"""
    tool = AIPreparationTool(data_dir)
    tool.create_knowledge_base(output_dir)

@cli.command()
@click.option('--data-dir', '-d', default='./confluence_data', help='数据目录')
@click.option('--output', '-o', default='content_summary.json', help='输出文件名')
def summary(data_dir, output):
    """创建内容摘要报告"""
    tool = AIPreparationTool(data_dir)
    tool.create_summary_report(output)

@cli.command()
@click.option('--data-dir', '-d', default='./confluence_data', help='数据目录')
def all(data_dir):
    """执行所有准备步骤"""
    tool = AIPreparationTool(data_dir)
    
    print("开始创建AI分析数据集...")
    tool.create_analysis_dataset()
    
    print("\n开始创建知识库...")
    tool.create_knowledge_base()
    
    print("\n开始创建内容摘要报告...")
    tool.create_summary_report()
    
    print("\n所有准备工作完成！")

if __name__ == '__main__':
    cli()