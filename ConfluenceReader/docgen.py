#!/usr/bin/env python3
"""
智能文档生成器CLI - 基于Confluence内容生成新文档
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import click
from colorama import init, Fore, Style
from tqdm import tqdm

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from document_generator import ConfluenceDocumentGenerator, DocumentType, GeneratedDocument
from content_analyzer import ContentAnalyzer
from confluence_client import ConfluenceAPIClient
from config import ConfigManager, Config

# 初始化colorama
init(autoreset=True)

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('document_generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DocumentGenerationManager:
    """文档生成管理器"""
    
    def __init__(self, config: Config):
        self.config = config
        self.api_client = ConfluenceAPIClient(
            base_url=config.confluence.url,
            username=config.confluence.username,
            api_token=config.confluence.api_token
        )
        self.generator = ConfluenceDocumentGenerator(
            output_dir="./generated_docs"
        )
        self.analyzer = ContentAnalyzer()
    
    def load_source_content(self, source_type: str, source_params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """加载源内容"""
        logger.info(f"开始加载源内容: {source_type}")
        
        if source_type == "space":
            space_key = source_params["space_key"]
            pages = self.api_client.get_space_pages(space_key)
            
            # 转换为标准格式
            content_list = []
            for page in tqdm(pages, desc="加载页面内容"):
                detailed_page = self.api_client.get_page_by_id(page.id, expand='body.storage,version,space,ancestors')
                if detailed_page:
                    content_list.append({
                        "id": detailed_page.id,
                        "title": detailed_page.title,
                        "content": detailed_page.content,
                        "space_key": detailed_page.space_key,
                        "version": detailed_page.version,
                        "created_date": detailed_page.created_date.isoformat(),
                        "modified_date": detailed_page.modified_date.isoformat(),
                        "author": detailed_page.author
                    })
            
            return content_list
        
        elif source_type == "page_tree":
            page_id = source_params["page_id"]
            max_depth = source_params.get("max_depth", 10)
            
            # 获取页面树
            all_pages = []
            pages_to_process = [(page_id, 0)]
            processed_ids = set()
            
            while pages_to_process:
                current_page_id, depth = pages_to_process.pop(0)
                
                if current_page_id in processed_ids or depth > max_depth:
                    continue
                    
                processed_ids.add(current_page_id)
                
                page = self.api_client.get_page_by_id(current_page_id)
                if page:
                    all_pages.append({
                        "id": page.id,
                        "title": page.title,
                        "content": page.content,
                        "space_key": page.space_key,
                        "version": page.version,
                        "created_date": page.created_date.isoformat(),
                        "modified_date": page.modified_date.isoformat(),
                        "author": page.author
                    })
                    
                    # 获取子页面
                    if depth < max_depth:
                        child_pages = self.api_client.get_child_pages(current_page_id)
                        for child in child_pages:
                            pages_to_process.append((child.id, depth + 1))
            
            return all_pages
        
        elif source_type == "search":
            cql = source_params["cql"]
            pages = self.api_client.search_content(cql)
            
            content_list = []
            for page in tqdm(pages, desc="搜索页面"):
                content_list.append({
                    "id": page.id,
                    "title": page.title,
                    "content": page.content,
                    "space_key": page.space_key,
                    "version": page.version,
                    "created_date": page.created_date.isoformat(),
                    "modified_date": page.modified_date.isoformat(),
                    "author": page.author
                })
            
            return content_list
        
        else:
            raise ValueError(f"不支持的源类型: {source_type}")
    
    def analyze_content_quality(self, content_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析内容质量"""
        logger.info("开始分析内容质量")
        
        analysis_results = {
            "total_pages": len(content_list),
            "quality_distribution": {},
            "average_score": 0.0,
            "issues_summary": {},
            "recommendations": []
        }
        
        total_score = 0
        quality_counts = {}
        issue_counts = {}
        
        for content in tqdm(content_list, desc="分析内容"):
            title = content.get('title', '')
            content_text = content.get('content', '')
            
            # 分析内容
            analysis = self.analyzer.analyze_content(title, content_text)
            
            # 更新统计
            total_score += analysis.overall_score
            quality_level = analysis.quality_level.value
            quality_counts[quality_level] = quality_counts.get(quality_level, 0) + 1
            
            # 统计问题类型
            for issue in analysis.issues:
                issue_type = issue.issue_type.value
                issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1
        
        # 计算平均值
        analysis_results["average_score"] = total_score / len(content_list) if content_list else 0
        analysis_results["quality_distribution"] = quality_counts
        analysis_results["issues_summary"] = issue_counts
        
        # 生成建议
        analysis_results["recommendations"] = self._generate_analysis_recommendations(
            analysis_results
        )
        
        return analysis_results
    
    def _generate_analysis_recommendations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """生成分析建议"""
        recommendations = []
        
        avg_score = analysis_results["average_score"]
        if avg_score < 70:
            recommendations.append("建议提升整体内容质量，重点关注低分文档")
        
        quality_dist = analysis_results["quality_distribution"]
        if quality_dist.get("poor", 0) + quality_dist.get("unacceptable", 0) > analysis_results["total_pages"] * 0.3:
            recommendations.append("超过30%的文档质量较差，建议进行内容优化")
        
        issues_summary = analysis_results["issues_summary"]
        if issues_summary:
            top_issues = sorted(issues_summary.items(), key=lambda x: x[1], reverse=True)[:3]
            for issue_type, count in top_issues:
                recommendations.append(f"'{issue_type}'问题较多({count}个)，建议重点解决")
        
        return recommendations
    
    def generate_documents(self, 
                          content_list: List[Dict[str, Any]],
                          generation_plan: List[Dict[str, Any]]) -> List[GeneratedDocument]:
        """生成文档"""
        logger.info(f"开始生成 {len(generation_plan)} 个文档")
        
        # 分析源内容
        content_analysis = self.generator.analyze_existing_content(content_list)
        
        generated_docs = []
        
        for plan in tqdm(generation_plan, desc="生成文档"):
            try:
                doc_type = DocumentType(plan["document_type"])
                title = plan["title"]
                space_key = plan["space_key"]
                
                # 过滤相关源内容
                relevant_content = self._filter_relevant_content(
                    content_list,
                    plan.get("filter_criteria", {})
                )
                
                if not relevant_content:
                    logger.warning(f"没有找到相关内容用于生成文档: {title}")
                    continue
                
                # 生成文档
                document = self.generator.generate_document(
                    relevant_content,
                    doc_type,
                    title,
                    space_key,
                    **plan.get("generation_params", {})
                )
                
                generated_docs.append(document)
                logger.info(f"成功生成文档: {title} (质量评分: {document.quality_score:.2f})")
                
            except Exception as e:
                logger.error(f"生成文档失败 {plan.get('title', 'unknown')}: {str(e)}")
                continue
        
        return generated_docs
    
    def _filter_relevant_content(self, content_list: List[Dict[str, Any]], 
                               filter_criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """过滤相关内容"""
        if not filter_criteria:
            return content_list
        
        filtered_content = []
        
        for content in content_list:
            # 按空间过滤
            if filter_criteria.get("space_key"):
                if content.get("space_key") != filter_criteria["space_key"]:
                    continue
            
            # 按关键词过滤
            if filter_criteria.get("keywords"):
                content_text = f"{content.get('title', '')} {content.get('content', '')}".lower()
                if not any(keyword.lower() in content_text for keyword in filter_criteria["keywords"]):
                    continue
            
            # 按质量评分过滤
            if filter_criteria.get("min_quality_score"):
                analysis = self.analyzer.analyze_content(
                    content.get('title', ''),
                    content.get('content', '')
                )
                if analysis.overall_score < filter_criteria["min_quality_score"]:
                    continue
            
            # 按日期过滤
            if filter_criteria.get("date_from"):
                # 这里需要实现日期比较逻辑
                pass
            
            filtered_content.append(content)
        
        return filtered_content
    
    def optimize_generated_documents(self, documents: List[GeneratedDocument]) -> List[GeneratedDocument]:
        """优化生成的文档"""
        logger.info(f"开始优化 {len(documents)} 个文档")
        
        optimized_docs = []
        
        for doc in tqdm(documents, desc="优化文档"):
            try:
                # 分析文档内容
                analysis = self.analyzer.analyze_content(doc.title, doc.content)
                
                # 如果质量评分较低，进行优化
                if analysis.overall_score < 80:
                    optimized_content = self.analyzer.optimize_content(doc.content, analysis)
                    doc.content = optimized_content
                    doc.quality_score = analysis.overall_score
                    logger.info(f"优化文档: {doc.title} (新质量评分: {doc.quality_score:.2f})")
                
                optimized_docs.append(doc)
                
            except Exception as e:
                logger.warning(f"优化文档失败 {doc.title}: {str(e)}")
                optimized_docs.append(doc)  # 使用原始文档
        
        return optimized_docs
    
    def publish_documents(self, documents: List[GeneratedDocument], 
                         space_key: str,
                         parent_page_id: Optional[str] = None,
                         create_hierarchy: bool = True) -> Dict[str, Any]:
        """发布文档到Confluence"""
        logger.info(f"开始发布 {len(documents)} 个文档到空间 {space_key}")
        
        from confluence_publisher import ConfluenceDocumentPublisher
        
        publisher = ConfluenceDocumentPublisher(self.api_client)
        
        # 如果需要创建层次结构
        if create_hierarchy and len(documents) > 3:
            logger.info("创建文档层次结构")
            hierarchy_config = {
                'space_key': space_key,
                'create_index_page': True,
                'create_type_index': True,
                'index_title': '生成文档索引'
            }
            documents = publisher.create_document_hierarchy(documents, hierarchy_config)
        
        # 批量发布文档
        results = publisher.publish_batch_documents(documents, space_key, parent_page_id)
        
        logger.info(f"发布完成: 成功 {results['summary']['successful']}, 失败 {results['summary']['failed']}")
        
        return results

@click.group()
def cli():
    """智能文档生成器 - 基于Confluence内容生成新文档"""
    pass

@cli.command()
@click.option('--source-type', '-s', 
              type=click.Choice(['space', 'page_tree', 'search']),
              required=True,
              help='源内容类型')
@click.option('--source-param', '-p', 
              multiple=True,
              help='源内容参数 (格式: key=value)')
@click.option('--output-dir', '-o', 
              default='./generated_docs',
              help='输出目录')
@click.option('--config', '-c', 
              default='.env',
              help='配置文件路径')
@click.option('--analyze-only', 
              is_flag=True,
              help='仅分析内容，不生成文档')
@click.option('--verbose', '-v', 
              is_flag=True,
              help='详细日志输出')
def analyze(source_type, source_param, output_dir, config, analyze_only, verbose):
    """分析源内容质量"""
    
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}智能文档生成器 - 内容分析")
        print(f"{Fore.CYAN}{'='*60}")
        
        # 加载配置
        print(f"{Fore.YELLOW}正在加载配置...")
        config_manager = ConfigManager(config)
        cfg = config_manager.load_config()
        
        if not cfg.validate():
            print(f"{Fore.RED}配置验证失败，请检查配置文件")
            return 1
        
        # 解析源参数
        source_params = {}
        for param in source_param:
            if '=' in param:
                key, value = param.split('=', 1)
                source_params[key] = value
        
        # 验证必需参数
        if source_type == 'space' and 'space_key' not in source_params:
            print(f"{Fore.RED}错误: 空间类型需要指定 space_key 参数")
            return 1
        elif source_type == 'page_tree' and 'page_id' not in source_params:
            print(f"{Fore.RED}错误: 页面树类型需要指定 page_id 参数")
            return 1
        elif source_type == 'search' and 'cql' not in source_params:
            print(f"{Fore.RED}错误: 搜索类型需要指定 cql 参数")
            return 1
        
        # 创建管理器
        manager = DocumentGenerationManager(cfg)
        
        # 加载源内容
        print(f"{Fore.YELLOW}正在加载源内容...")
        content_list = manager.load_source_content(source_type, source_params)
        print(f"{Fore.GREEN}成功加载 {len(content_list)} 个页面")
        
        # 分析内容质量
        print(f"{Fore.YELLOW}正在分析内容质量...")
        analysis_results = manager.analyze_content_quality(content_list)
        
        # 显示分析结果
        print(f"\n{Fore.GREEN}分析结果:")
        print(f"{Fore.WHITE}总页面数: {analysis_results['total_pages']}")
        print(f"{Fore.WHITE}平均质量评分: {analysis_results['average_score']:.1f}/100")
        
        print(f"\n{Fore.CYAN}质量分布:")
        for quality, count in analysis_results['quality_distribution'].items():
            percentage = (count / analysis_results['total_pages']) * 100
            print(f"{Fore.WHITE}  {quality}: {count} 个 ({percentage:.1f}%)")
        
        if analysis_results['issues_summary']:
            print(f"\n{Fore.YELLOW}主要问题:")
            for issue_type, count in sorted(analysis_results['issues_summary'].items(), 
                                          key=lambda x: x[1], reverse=True)[:5]:
                print(f"{Fore.WHITE}  {issue_type}: {count} 个")
        
        if analysis_results['recommendations']:
            print(f"\n{Fore.CYAN}改进建议:")
            for rec in analysis_results['recommendations']:
                print(f"{Fore.WHITE}  - {rec}")
        
        # 保存分析结果
        analysis_file = Path(output_dir) / f"content_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        analysis_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_results, f, ensure_ascii=False, indent=2)
        
        print(f"\n{Fore.GREEN}分析结果已保存到: {analysis_file}")
        
        if analyze_only:
            print(f"\n{Fore.GREEN}分析模式完成！")
            return 0
        
        # 生成文档建议
        print(f"\n{Fore.CYAN}基于分析结果，建议生成以下类型文档:")
        
        suggested_docs = suggest_documents_based_on_analysis(analysis_results, content_list)
        for i, doc in enumerate(suggested_docs, 1):
            print(f"{Fore.WHITE}{i}. {doc['title']} ({doc['type']})")
            print(f"   原因: {doc['reason']}")
        
        print(f"\n{Fore.YELLOW}使用 'docgen generate' 命令生成文档")
        
        return 0
        
    except Exception as e:
        print(f"{Fore.RED}错误: {str(e)}")
        logger.exception("分析过程失败")
        return 1

@cli.command()
@click.option('--source-type', '-s', 
              type=click.Choice(['space', 'page_tree', 'search']),
              required=True,
              help='源内容类型')
@click.option('--source-param', '-p', 
              multiple=True,
              help='源内容参数 (格式: key=value)')
@click.option('--generation-plan', '-g',
              help='生成计划JSON文件路径')
@click.option('--output-dir', '-o', 
              default='./generated_docs',
              help='输出目录')
@click.option('--space-key', '-k',
              help='目标空间密钥')
@click.option('--parent-page-id',
              help='父页面ID')
@click.option('--publish/--no-publish',
              default=False,
              help='是否发布到Confluence')
@click.option('--optimize/--no-optimize',
              default=True,
              help='是否优化生成内容')
@click.option('--create-hierarchy/--no-hierarchy',
              default=True,
              help='是否创建层次结构')
@click.option('--config', '-c', 
              default='.env',
              help='配置文件路径')
@click.option('--verbose', '-v', 
              is_flag=True,
              help='详细日志输出')
def generate(source_type, source_param, generation_plan, output_dir, space_key, 
            parent_page_id, publish, optimize, create_hierarchy, config, verbose):
    """生成新文档"""
    
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}智能文档生成器 - 文档生成")
        print(f"{Fore.CYAN}{'='*60}")
        
        # 加载配置
        print(f"{Fore.YELLOW}正在加载配置...")
        config_manager = ConfigManager(config)
        cfg = config_manager.load_config()
        
        if not cfg.validate():
            print(f"{Fore.RED}配置验证失败，请检查配置文件")
            return 1
        
        # 解析源参数
        source_params = {}
        for param in source_param:
            if '=' in param:
                key, value = param.split('=', 1)
                source_params[key] = value
        
        # 验证必需参数
        if source_type == 'space' and 'space_key' not in source_params:
            print(f"{Fore.RED}错误: 空间类型需要指定 space_key 参数")
            return 1
        elif source_type == 'page_tree' and 'page_id' not in source_params:
            print(f"{Fore.RED}错误: 页面树类型需要指定 page_id 参数")
            return 1
        elif source_type == 'search' and 'cql' not in source_params:
            print(f"{Fore.RED}错误: 搜索类型需要指定 cql 参数")
            return 1
        
        # 如果没有提供生成计划，使用交互式模式
        if not generation_plan:
            generation_plan = interactive_generation_plan()
            if not generation_plan:
                print(f"{Fore.YELLOW}用户取消了文档生成")
                return 0
        else:
            # 从文件加载生成计划
            plan_file = Path(generation_plan)
            if not plan_file.exists():
                print(f"{Fore.RED}生成计划文件不存在: {generation_plan}")
                return 1
            
            with open(plan_file, 'r', encoding='utf-8') as f:
                generation_plan = json.load(f)
        
        # 创建管理器
        manager = DocumentGenerationManager(cfg)
        
        # 加载源内容
        print(f"{Fore.YELLOW}正在加载源内容...")
        content_list = manager.load_source_content(source_type, source_params)
        print(f"{Fore.GREEN}成功加载 {len(content_list)} 个页面")
        
        if not content_list:
            print(f"{Fore.RED}没有找到源内容，无法生成文档")
            return 1
        
        # 生成文档
        print(f"{Fore.YELLOW}正在生成 {len(generation_plan)} 个文档...")
        documents = manager.generate_documents(content_list, generation_plan)
        print(f"{Fore.GREEN}成功生成 {len(documents)} 个文档")
        
        if not documents:
            print(f"{Fore.RED}文档生成失败")
            return 1
        
        # 优化文档
        if optimize:
            print(f"{Fore.YELLOW}正在优化生成文档...")
            documents = manager.optimize_generated_documents(documents)
            print(f"{Fore.GREEN}文档优化完成")
        
        # 保存生成的文档
        print(f"{Fore.YELLOW}正在保存生成的文档...")
        saved_files = []
        for doc in documents:
            try:
                # 保存为Markdown格式
                md_file = manager.generator.save_generated_document(doc, "markdown")
                saved_files.append(md_file)
                
                # 保存为JSON格式（包含元数据）
                json_file = manager.generator.save_generated_document(doc, "json")
                saved_files.append(json_file)
                
            except Exception as e:
                logger.warning(f"保存文档失败 {doc.title}: {str(e)}")
                continue
        
        print(f"{Fore.GREEN}文档保存完成，共保存 {len(saved_files)} 个文件")
        
        # 生成生成报告
        report_file = manager.generator.generate_generation_report(documents)
        print(f"{Fore.GREEN}生成报告已保存: {report_file}")
        
        # 发布到Confluence
        if publish:
            if not space_key:
                print(f"{Fore.RED}错误: 发布到Confluence需要指定目标空间")
                return 1
            
            print(f"{Fore.YELLOW}正在发布文档到Confluence空间 {space_key}...")
            publish_results = manager.publish_documents(
                documents, space_key, parent_page_id, create_hierarchy
            )
            
            print(f"\n{Fore.GREEN}发布结果:")
            summary = publish_results["summary"]
            print(f"{Fore.WHITE}成功: {summary['successful']}")
            print(f"{Fore.WHITE}失败: {summary['failed']}")
            print(f"{Fore.WHITE}成功率: {summary['success_rate']:.1%}")
            
            if summary['failed'] > 0:
                print(f"\n{Fore.YELLOW}失败的文档:")
                for title, result in publish_results["results"].items():
                    if result["status"] != "success":
                        print(f"{Fore.RED}  - {title}: {result.get('error', '未知错误')}")
        
        print(f"\n{Fore.GREEN}{'='*60}")
        print(f"{Fore.GREEN}文档生成完成！")
        print(f"{Fore.WHITE}生成文档: {len(documents)} 个")
        print(f"{Fore.WHITE}保存文件: {len(saved_files)} 个")
        if publish:
            print(f"{Fore.WHITE}发布成功: {publish_results['summary']['successful']} 个")
        print(f"{Fore.GREEN}{'='*60}")
        
        return 0
        
    except Exception as e:
        print(f"{Fore.RED}错误: {str(e)}")
        logger.exception("文档生成失败")
        return 1

def suggest_documents_based_on_analysis(analysis_results: Dict[str, Any], content_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """基于分析结果推荐文档类型"""
    suggestions = []
    
    # 基于质量分布推荐
    quality_dist = analysis_results["quality_distribution"]
    total_pages = analysis_results["total_pages"]
    
    # 如果低质量页面较多，建议生成最佳实践文档
    if quality_dist.get("poor", 0) + quality_dist.get("unacceptable", 0) > total_pages * 0.3:
        suggestions.append({
            "title": "文档编写最佳实践指南",
            "type": "best_practices",
            "reason": "检测到较多低质量文档，需要编写规范指导"
        })
    
    # 基于问题类型推荐
    issues_summary = analysis_results["issues_summary"]
    if issues_summary:
        top_issues = sorted(issues_summary.items(), key=lambda x: x[1], reverse=True)
        
        for issue_type, count in top_issues[:3]:
            if issue_type == "missing_information":
                suggestions.append({
                    "title": "文档完整性检查清单",
                    "type": "checklist",
                    "reason": f"发现{count}个信息缺失问题，需要完善文档模板"
                })
            elif issue_type == "technical_inaccuracy":
                suggestions.append({
                    "title": "技术文档审核指南",
                    "type": "technical_guide",
                    "reason": f"发现{count}个技术准确性问题，需要审核流程"
                })
            elif issue_type == "poor_structure":
                suggestions.append({
                    "title": "文档结构优化指南",
                    "type": "user_manual",
                    "reason": f"发现{count}个结构问题，需要结构优化指导"
                })
    
    # 基于内容主题推荐
    if content_list:
        # 简单的主题分析
        titles = [content.get("title", "") for content in content_list]
        
        # 如果有较多API相关内容
        api_count = sum(1 for title in titles if "API" in title or "接口" in title)
        if api_count > len(content_list) * 0.2:
            suggestions.append({
                "title": "API文档编写规范",
                "type": "api_documentation",
                "reason": f"检测到{api_count}个API相关文档，需要统一规范"
            })
        
        # 如果有较多故障排除内容
        troubleshooting_count = sum(1 for title in titles if "故障" in title or "问题" in title or "解决" in title)
        if troubleshooting_count > len(content_list) * 0.15:
            suggestions.append({
                "title": "故障排除文档模板",
                "type": "troubleshooting",
                "reason": f"检测到{troubleshooting_count}个故障排除相关文档，需要标准化模板"
            })
    
    return suggestions[:5]  # 最多返回5个建议

def interactive_generation_plan() -> List[Dict[str, Any]]:
    """交互式生成计划"""
    print(f"\n{Fore.CYAN}交互式文档生成计划")
    print(f"{Fore.CYAN}{'='*40}")
    
    generation_plan = []
    
    while True:
        print(f"\n{Fore.YELLOW}请选择要生成的文档类型:")
        print(f"{Fore.WHITE}1. 技术指南 (technical_guide)")
        print(f"{Fore.WHITE}2. API文档 (api_documentation)")
        print(f"{Fore.WHITE}3. 用户手册 (user_manual)")
        print(f"{Fore.WHITE}4. 故障排除 (troubleshooting)")
        print(f"{Fore.WHITE}5. 最佳实践 (best_practices)")
        print(f"{Fore.WHITE}6. 完成选择")
        
        choice = input(f"\n{Fore.YELLOW}请选择 (1-6): ").strip()
        
        if choice == '6':
            break
        elif choice in ['1', '2', '3', '4', '5']:
            doc_types = [
                'technical_guide',
                'api_documentation', 
                'user_manual',
                'troubleshooting',
                'best_practices'
            ]
            
            doc_type = doc_types[int(choice) - 1]
            
            title = input(f"{Fore.YELLOW}请输入文档标题: ").strip()
            if not title:
                print(f"{Fore.RED}标题不能为空，跳过此文档")
                continue
            
            space_key = input(f"{Fore.YELLOW}请输入目标空间密钥: ").strip()
            if not space_key:
                print(f"{Fore.RED}空间密钥不能为空，跳过此文档")
                continue
            
            # 询问是否添加过滤条件
            add_filter = input(f"{Fore.YELLOW}是否添加内容过滤条件? (y/N): ").strip().lower()
            filter_criteria = {}
            
            if add_filter == 'y':
                keywords = input(f"{Fore.YELLOW}请输入关键词 (用逗号分隔): ").strip()
                if keywords:
                    filter_criteria["keywords"] = [k.strip() for k in keywords.split(',')]
                
                min_quality = input(f"{Fore.YELLOW}请输入最低质量评分 (0-100): ").strip()
                if min_quality and min_quality.isdigit():
                    filter_criteria["min_quality_score"] = int(min_quality)
            
            generation_plan.append({
                "document_type": doc_type,
                "title": title,
                "space_key": space_key,
                "filter_criteria": filter_criteria
            })
            
            print(f"{Fore.GREEN}已添加文档生成计划: {title}")
        else:
            print(f"{Fore.RED}无效选择，请重新输入")
    
    return generation_plan

if __name__ == '__main__':
    from datetime import datetime
    cli()