#!/usr/bin/env python3
"""
Confluence Reader - 将Confluence内容下载到本地进行AI分析
"""

import os
import sys
import time
import logging
from pathlib import Path
from typing import List, Optional, Dict
import concurrent.futures
from tqdm import tqdm
import click
from colorama import init, Fore, Style

from confluence_client import ConfluenceAPIClient, ConfluencePage
from content_processor import ContentProcessor
from config import ConfigManager, Config

# 初始化colorama
init(autoreset=True)

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('confluence_reader.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ConfluenceReader:
    """Confluence内容读取器主类"""
    
    def __init__(self, config: Config):
        self.config = config
        self.api_client = ConfluenceAPIClient(
            base_url=config.confluence.url,
            username=config.confluence.username,
            api_token=config.confluence.api_token
        )
        self.content_processor = ContentProcessor(config.download.path)
        self.processed_pages = set()
        
    def download_space(self, space_key: str, incremental: bool = True) -> List[Dict]:
        """下载整个空间的内容"""
        logger.info(f"开始下载空间: {space_key}")
        
        # 获取空间中的所有页面
        pages = self.api_client.get_space_pages(space_key)
        logger.info(f"空间 {space_key} 共有 {len(pages)} 个页面")
        
        # 过滤已处理的页面（增量更新）
        if incremental:
            processed_page_ids = set(self.content_processor.get_processed_pages())
            pages = [p for p in pages if p.id not in processed_page_ids]
            logger.info(f"增量更新: 需要处理 {len(pages)} 个新页面")
        
        # 处理页面
        results = self._process_pages_concurrently(pages)
        
        logger.info(f"空间 {space_key} 处理完成，共处理 {len(results)} 个页面")
        return results
    
    def download_page_tree(self, page_id: str, max_depth: int = 10) -> List[Dict]:
        """下载页面树（包括所有子页面）"""
        logger.info(f"开始下载页面树，根页面ID: {page_id}")
        
        all_pages = []
        pages_to_process = [(page_id, 0)]  # (page_id, depth)
        processed_ids = set()
        
        while pages_to_process:
            current_page_id, depth = pages_to_process.pop(0)
            
            if current_page_id in processed_ids or depth > max_depth:
                continue
                
            processed_ids.add(current_page_id)
            
            # 获取页面信息
            page = self.api_client.get_page_by_id(current_page_id)
            if not page:
                continue
                
            all_pages.append(page)
            
            # 获取子页面
            if depth < max_depth:
                child_pages = self.api_client.get_child_pages(current_page_id)
                for child in child_pages:
                    pages_to_process.append((child.id, depth + 1))
        
        logger.info(f"页面树共有 {len(all_pages)} 个页面")
        
        # 处理页面
        results = self._process_pages_concurrently(all_pages)
        
        logger.info(f"页面树处理完成，共处理 {len(results)} 个页面")
        return results
    
    def download_single_page(self, page_id: str) -> Optional[Dict]:
        """下载单个页面"""
        logger.info(f"开始下载单个页面: {page_id}")
        
        page = self.api_client.get_page_by_id(page_id)
        if not page:
            logger.error(f"页面不存在: {page_id}")
            return None
        
        return self._process_single_page(page)
    
    def search_and_download(self, cql: str) -> List[Dict]:
        """搜索并下载内容"""
        logger.info(f"开始搜索并下载内容，CQL: {cql}")
        
        pages = self.api_client.search_content(cql)
        logger.info(f"搜索到 {len(pages)} 个页面")
        
        results = self._process_pages_concurrently(pages)
        
        logger.info(f"搜索内容处理完成，共处理 {len(results)} 个页面")
        return results
    
    def _process_single_page(self, page: ConfluencePage) -> Dict:
        """处理单个页面"""
        try:
            # 获取附件信息
            attachments = self.api_client.get_page_attachments(page.id)
            
            # 准备页面数据
            page_data = {
                'id': page.id,
                'title': page.title,
                'space_key': page.space_key,
                'content': page.content,
                'version': page.version,
                'created_date': page.created_date,
                'modified_date': page.modified_date,
                'author': page.author,
                'parent_id': page.parent_id,
                'attachments': attachments
            }
            
            # 处理内容
            result = self.content_processor.process_page(
                page_data, 
                include_attachments=self.config.output.include_attachments
            )
            
            # 下载附件
            if self.config.output.include_attachments and attachments:
                self._download_attachments(page.id, attachments)
            
            # 更新元数据
            self.content_processor.update_metadata(result)
            
            return result
            
        except Exception as e:
            logger.error(f"处理页面失败 {page.id}: {str(e)}")
            raise
    
    def _process_pages_concurrently(self, pages: List[ConfluencePage]) -> List[Dict]:
        """并发处理多个页面"""
        results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.config.download.max_workers) as executor:
            # 提交任务
            future_to_page = {
                executor.submit(self._process_single_page, page): page 
                for page in pages
            }
            
            # 处理结果
            with tqdm(total=len(pages), desc="处理页面") as pbar:
                for future in concurrent.futures.as_completed(future_to_page):
                    page = future_to_page[future]
                    try:
                        result = future.result()
                        if result:
                            results.append(result)
                        pbar.update(1)
                        pbar.set_description(f"处理页面: {page.title[:30]}...")
                    except Exception as e:
                        logger.error(f"处理页面 {page.id} 失败: {str(e)}")
                        pbar.update(1)
                    
                    # 速率限制
                    time.sleep(self.config.download.rate_limit_delay)
        
        return results
    
    def _download_attachments(self, page_id: str, attachments: List[Dict]):
        """下载附件"""
        attachments_dir = os.path.join(self.config.download.path, 'attachments', page_id)
        os.makedirs(attachments_dir, exist_ok=True)
        
        for attachment in attachments:
            try:
                self.api_client.download_attachment(attachment['id'], attachments_dir)
            except Exception as e:
                logger.warning(f"下载附件失败 {attachment.get('title', 'unknown')}: {str(e)}")

@click.command()
@click.option('--space', '-s', help='Confluence空间密钥')
@click.option('--page-id', '-p', help='页面ID')
@click.option('--cql', '-q', help='CQL搜索查询')
@click.option('--output', '-o', default='./confluence_data', help='输出目录')
@click.option('--config', '-c', default='.env', help='配置文件路径')
@click.option('--incremental/--full', default=True, help='增量更新或全量下载')
@click.option('--max-depth', default=10, help='页面树最大深度')
@click.option('--workers', '-w', default=5, help='并发工作线程数')
@click.option('--verbose', '-v', is_flag=True, help='详细日志输出')
def main(space, page_id, cql, output, config, incremental, max_depth, workers, verbose):
    """Confluence Reader - 将Confluence内容下载到本地进行AI分析"""
    
    # 设置日志级别
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # 打印欢迎信息
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}Confluence Reader")
        print(f"{Fore.CYAN}将Confluence内容下载到本地进行AI分析")
        print(f"{Fore.CYAN}{'='*60}")
        
        # 加载配置
        print(f"{Fore.YELLOW}正在加载配置...")
        config_manager = ConfigManager(config)
        cfg = config_manager.load_config()
        
        # 验证配置
        if not cfg.validate():
            print(f"{Fore.RED}配置验证失败，请检查配置文件")
            return 1
        
        # 更新配置
        cfg.download.path = output
        cfg.download.max_workers = workers
        cfg.download.incremental = incremental
        
        # 显示配置摘要
        print(f"{Fore.GREEN}配置加载成功")
        summary = cfg.get_summary()
        print(f"{Fore.WHITE}Confluence URL: {summary['confluence_url']}")
        print(f"{Fore.WHITE}输出目录: {summary['download_path']}")
        print(f"{Fore.WHITE}工作线程: {summary['max_workers']}")
        print(f"{Fore.WHITE}增量更新: {summary['incremental']}")
        print()
        
        # 创建读取器
        reader = ConfluenceReader(cfg)
        
        # 执行相应的操作
        results = []
        
        if space:
            print(f"{Fore.BLUE}开始下载空间: {space}")
            results = reader.download_space(space, incremental)
            
        elif page_id:
            print(f"{Fore.BLUE}开始下载页面树，根页面ID: {page_id}")
            results = reader.download_page_tree(page_id, max_depth)
            
        elif cql:
            print(f"{Fore.BLUE}开始搜索并下载内容，CQL: {cql}")
            results = reader.search_and_download(cql)
            
        else:
            print(f"{Fore.RED}错误: 必须指定 --space, --page-id 或 --cql 参数之一")
            return 1
        
        # 显示结果摘要
        print(f"\n{Fore.GREEN}{'='*60}")
        print(f"{Fore.GREEN}处理完成！")
        print(f"{Fore.GREEN}共处理 {len(results)} 个页面")
        
        if results:
            total_words = sum(result.get('word_count', 0) for result in results)
            total_attachments = sum(len(result.get('attachments', [])) for result in results)
            
            print(f"{Fore.WHITE}总字数: {total_words:,}")
            print(f"{Fore.WHITE}总附件数: {total_attachments}")
            print(f"{Fore.WHITE}输出目录: {output}")
            
            # 显示前5个处理成功的页面
            if len(results) > 0:
                print(f"\n{Fore.CYAN}成功处理的页面:")
                for i, result in enumerate(results[:5], 1):
                    print(f"{Fore.WHITE}{i}. {result['title']} (字数: {result.get('word_count', 0)})")
                
                if len(results) > 5:
                    print(f"{Fore.WHITE}... 还有 {len(results) - 5} 个页面")
        
        print(f"{Fore.GREEN}{'='*60}")
        return 0
        
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}用户中断操作")
        return 1
    except Exception as e:
        print(f"{Fore.RED}错误: {str(e)}")
        logger.exception("程序执行失败")
        return 1

if __name__ == '__main__':
    sys.exit(main())