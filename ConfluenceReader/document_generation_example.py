#!/usr/bin/env python3
"""
智能文档生成示例 - 展示完整的文档生成和分析流程
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from document_generator import ConfluenceDocumentGenerator, DocumentType, GeneratedDocument
from content_analyzer import ContentAnalyzer
from content_validator import ContentValidator, ValidationLevel
from confluence_publisher import ConfluenceDocumentPublisher

class DocumentGenerationExample:
    """文档生成示例类"""
    
    def __init__(self):
        self.generator = ConfluenceDocumentGenerator(output_dir="./example_generated")
        self.analyzer = ContentAnalyzer()
        self.validator = ContentValidator(validation_level=ValidationLevel.STANDARD)
    
    def create_sample_source_content(self) -> list:
        """创建示例源内容"""
        return [
            {
                "id": "api_guide_1",
                "title": "用户认证API使用指南",
                "content": """
                # 用户认证API
                
                ## 概述
                用户认证API提供了用户登录、注册、权限验证等功能。
                
                ## 认证流程
                1. 用户提交用户名和密码
                2. 系统验证用户凭证
                3. 生成JWT令牌
                4. 返回认证结果
                
                ## 代码示例
                ```python
                import requests
                
                def authenticate_user(username, password):
                    url = "https://api.example.com/auth/login"
                    data = {
                        "username": username,
                        "password": password
                    }
                    response = requests.post(url, json=data)
                    return response.json()
                ```
                
                ## 错误处理
                当认证失败时，系统会返回401状态码和错误信息。
                """,
                "space_key": "DEV",
                "version": 1,
                "created_date": "2024-01-15T10:00:00Z",
                "modified_date": "2024-01-15T10:00:00Z",
                "author": "张三"
            },
            {
                "id": "api_guide_2", 
                "title": "数据查询API最佳实践",
                "content": """
                # 数据查询API最佳实践
                
                ## 概述
                数据查询API用于从数据库中检索信息，支持分页、过滤、排序等功能。
                
                ## 查询参数
                - `page`: 页码，默认为1
                - `limit`: 每页数量，默认为20
                - `sort`: 排序字段
                - `filter`: 过滤条件
                
                ## 性能优化
                1. 使用索引字段进行过滤
                2. 限制返回字段数量
                3. 合理使用缓存
                
                ## 代码示例
                ```python
                def query_data(endpoint, params):
                    url = f"https://api.example.com/{endpoint}"
                    response = requests.get(url, params=params)
                    return response.json()
                ```
                """,
                "space_key": "DEV",
                "version": 2,
                "created_date": "2024-01-16T14:30:00Z",
                "modified_date": "2024-01-16T14:30:00Z",
                "author": "李四"
            },
            {
                "id": "error_handling_1",
                "title": "常见API错误及解决方案",
                "content": """
                # 常见API错误及解决方案
                
                ## 401 Unauthorized
                **症状**: 请求返回401状态码
                **原因**: 认证令牌无效或已过期
                **解决方案**: 
                1. 重新获取认证令牌
                2. 检查令牌有效期
                3. 确认权限配置
                
                ## 403 Forbidden
                **症状**: 请求返回403状态码
                **原因**: 用户权限不足
                **解决方案**:
                1. 检查用户角色权限
                2. 联系管理员提升权限
                3. 确认资源访问控制
                
                ## 404 Not Found
                **症状**: 请求返回404状态码
                **原因**: 请求的资源不存在
                **解决方案**:
                1. 检查API端点URL
                2. 确认资源ID是否正确
                3. 验证资源是否已被删除
                """,
                "space_key": "DEV",
                "version": 1,
                "created_date": "2024-01-17T09:15:00Z",
                "modified_date": "2024-01-17T09:15:00Z",
                "author": "王五"
            }
        ]
    
    def demonstrate_content_analysis(self):
        """演示内容分析"""
        print("=== 内容分析演示 ===\n")
        
        source_content = self.create_sample_source_content()
        
        print(f"分析 {len(source_content)} 个源内容文档...\n")
        
        # 分析每个文档
        for content in source_content:
            print(f"文档: {content['title']}")
            analysis = self.analyzer.analyze_content(content['title'], content['content'])
            
            print(f"  质量评分: {analysis.overall_score:.1f}/100")
            print(f"  质量等级: {analysis.quality_level.value}")
            print(f"  字数: {analysis.metrics.word_count}")
            print(f"  技术术语密度: {analysis.metrics.technical_term_density:.3f}")
            print(f"  发现的问题: {len(analysis.issues)} 个")
            
            if analysis.strengths:
                print(f"  优点: {', '.join(analysis.strengths[:2])}")
            
            if analysis.issues:
                print(f"  主要问题:")
                for issue in sorted(analysis.issues, key=lambda x: x.severity, reverse=True)[:2]:
                    print(f"    - {issue.description}")
            
            print()
        
        # 整体分析
        print("整体内容分析:")
        overall_analysis = self.generator.analyze_existing_content(source_content)
        
        print(f"  发现的主题: {len(overall_analysis['topics'])}")
        print(f"  热门主题:")
        for topic, count in sorted(overall_analysis['topics'].items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"    - {topic}: {count} 次")
        
        print(f"  内容空白: {len(overall_analysis['gaps'])}")
        for gap in overall_analysis['gaps']:
            print(f"    - {gap}")
        
        print(f"  生成机会: {len(overall_analysis['opportunities'])}")
        for opportunity in overall_analysis['opportunities'][:3]:
            print(f"    - {opportunity['type']}: {opportunity.get('topic', 'N/A')}")
    
    def demonstrate_document_generation(self):
        """演示文档生成"""
        print("\n=== 文档生成演示 ===\n")
        
        source_content = self.create_sample_source_content()
        
        # 生成不同类型的文档
        generation_plan = [
            {
                "document_type": "api_documentation",
                "title": "API开发完整指南",
                "space_key": "DEV",
                "filter_criteria": {
                    "keywords": ["API", "接口"]
                }
            },
            {
                "document_type": "best_practices", 
                "title": "API设计与实现最佳实践",
                "space_key": "DEV",
                "filter_criteria": {
                    "keywords": ["最佳实践", "设计"]
                }
            },
            {
                "document_type": "troubleshooting",
                "title": "API常见问题解决方案手册",
                "space_key": "DEV",
                "filter_criteria": {
                    "keywords": ["错误", "问题", "解决"]
                }
            }
        ]
        
        print("生成文档计划:")
        for plan in generation_plan:
            print(f"  - {plan['title']} ({plan['document_type']})")
        
        print("\n开始生成文档...")
        generated_docs = self.generator.generate_batch_documents(
            source_content, generation_plan
        )
        
        print(f"\n成功生成 {len(generated_docs)} 个文档:\n")
        
        for doc in generated_docs:
            print(f"文档: {doc.title}")
            print(f"  类型: {doc.document_type.value}")
            print(f"  空间: {doc.space_key}")
            print(f"  质量评分: {doc.quality_score:.2f}")
            print(f"  源页面数: {len(doc.source_pages)}")
            print(f"  字数: {len(doc.content.split())}")
            print(f"  生成时间: {doc.generated_at.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # 显示内容摘要
            content_preview = ' '.join(doc.content.split()[:50]) + "..."
            print(f"  内容预览: {content_preview}")
            print()
    
    def demonstrate_content_validation(self):
        """演示内容验证"""
        print("=== 内容验证演示 ===\n")
        
        source_content = self.create_sample_source_content()
        
        # 生成一个文档用于验证
        generation_plan = [{
            "document_type": "technical_guide",
            "title": "API集成技术指南",
            "space_key": "DEV",
            "filter_criteria": {"keywords": ["API"]}
        }]
        
        generated_docs = self.generator.generate_batch_documents(
            source_content, generation_plan
        )
        
        if generated_docs:
            doc = generated_docs[0]
            print(f"验证文档: {doc.title}")
            print(f"文档类型: {doc.document_type.value}")
            
            # 执行验证
            validation_result = self.validator.validate_content(
                title=doc.title,
                content=doc.content,
                document_type=doc.document_type.value
            )
            
            print(f"\n验证结果:")
            print(f"  总体评分: {validation_result.overall_score:.1f}/100")
            print(f"  是否有效: {'✅ 通过' if validation_result.is_valid else '❌ 未通过'}")
            print(f"  发现问题: {len(validation_result.issues)} 个")
            
            if validation_result.quality_metrics:
                print(f"\n质量指标:")
                for metric, score in validation_result.quality_metrics.items():
                    print(f"  {metric}: {score:.1f}/100")
            
            if validation_result.issues:
                print(f"\n主要问题:")
                # 按严重程度排序，显示前5个
                sorted_issues = sorted(validation_result.issues, key=lambda x: x.severity, reverse=True)
                for issue in sorted_issues[:5]:
                    print(f"  [{issue.severity}/5] {issue.description}")
                    if issue.suggestion:
                        print(f"    建议: {issue.suggestion}")
            
            if validation_result.recommendations:
                print(f"\n改进建议:")
                for rec in validation_result.recommendations:
                    print(f"  - {rec}")
    
    def demonstrate_document_optimization(self):
        """演示文档优化"""
        print("\n=== 文档优化演示 ===\n")
        
        # 创建一个质量较低的示例文档
        low_quality_content = """
        # API使用指南
        
        这个文档描述了api的使用方法。api是很重要的技术。
        
        api的使用步骤如下：
        第一步：准备api密钥
        第二步：调用api接口
        第三步：处理api响应
        
        api的使用注意事项：
        - 注意api的调用频率限制
        - 注意api的认证方式
        - 注意api的错误处理
        
        总的来说，api是一个很有用的技术，大家应该好好学习api的使用方法。
        """
        
        print("优化前的低质量内容:")
        print(low_quality_content)
        
        # 分析内容
        analysis = self.analyzer.analyze_content("API使用指南", low_quality_content)
        
        print(f"\n优化前分析:")
        print(f"  质量评分: {analysis.overall_score:.1f}/100")
        print(f"  质量等级: {analysis.quality_level.value}")
        print(f"  发现问题: {len(analysis.issues)} 个")
        
        # 优化内容
        optimized_content = self.analyzer.optimize_content(low_quality_content, analysis)
        
        print(f"\n优化后的内容:")
        print(optimized_content)
        
        # 重新分析优化后的内容
        new_analysis = self.analyzer.analyze_content("API使用指南", optimized_content)
        
        print(f"\n优化后分析:")
        print(f"  新质量评分: {new_analysis.overall_score:.1f}/100")
        print(f"  新质量等级: {new_analysis.quality_level.value}")
        print(f"  发现问题: {len(new_analysis.issues)} 个")
    
    def demonstrate_batch_processing(self):
        """演示批量处理"""
        print("\n=== 批量处理演示 ===\n")
        
        # 创建多个示例文档
        test_documents = []
        
        for i in range(5):
            doc = GeneratedDocument(
                title=f"测试文档 {i+1}",
                content=f"""
                # 测试文档 {i+1}
                
                这是第{i+1}个测试文档的内容。
                
                ## 概述
                本文档用于测试批量处理功能。
                
                ## 主要内容
                包含一些示例内容和技术术语如API、数据库、算法等。
                
                ## 结论
                这是测试文档{i+1}的结束部分。
                """,
                document_type=DocumentType.TECHNICAL_GUIDE,
                space_key="TEST",
                quality_score=0.75 + (i * 0.05)  # 不同的质量评分
            )
            test_documents.append(doc)
        
        print(f"创建 {len(test_documents)} 个测试文档进行批量验证...")
        
        # 批量验证
        documents_data = []
        for doc in test_documents:
            documents_data.append({
                "title": doc.title,
                "content": doc.content,
                "document_type": doc.document_type.value
            })
        
        batch_results = self.validator.validate_batch_content(documents_data)
        
        print(f"\n批量验证结果:")
        print(f"  总文档数: {len(batch_results)}")
        
        valid_count = sum(1 for result in batch_results.values() if result.is_valid)
        avg_score = sum(result.overall_score for result in batch_results.values()) / len(batch_results)
        
        print(f"  有效文档: {valid_count}/{len(batch_results)}")
        print(f"  平均评分: {avg_score:.1f}/100")
        
        # 显示每个文档的验证结果
        print(f"\n详细结果:")
        for title, result in batch_results.items():
            status = "✅ 通过" if result.is_valid else "❌ 未通过"
            print(f"  {title}: {status} (评分: {result.overall_score:.1f})")
    
    def save_example_files(self):
        """保存示例文件"""
        print("\n=== 保存示例文件 ===\n")
        
        source_content = self.create_sample_source_content()
        
        # 生成一个示例文档
        generation_plan = [{
            "document_type": "technical_guide",
            "title": "API开发最佳实践完整指南",
            "space_key": "DEV",
            "filter_criteria": {"keywords": ["API"]}
        }]
        
        generated_docs = self.generator.generate_batch_documents(
            source_content, generation_plan
        )
        
        if generated_docs:
            doc = generated_docs[0]
            
            # 保存为Markdown格式
            md_file = self.generator.save_generated_document(doc, "markdown")
            print(f"Markdown文件已保存: {md_file}")
            
            # 保存为JSON格式
            json_file = self.generator.save_generated_document(doc, "json")
            print(f"JSON文件已保存: {json_file}")
            
            # 保存为HTML格式
            html_file = self.generator.save_generated_document(doc, "html")
            print(f"HTML文件已保存: {html_file}")
            
            # 生成验证报告
            validation_result = self.validator.validate_content(
                doc.title, doc.content, doc.document_type.value
            )
            
            report_content = self.validator.generate_validation_report(
                doc.title, validation_result, detailed=True
            )
            
            report_file = Path("./example_generated") / f"validation_report_{doc.title.replace(' ', '_')}.txt"
            report_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            print(f"验证报告已保存: {report_file}")
            
            # 生成生成报告
            report_file = self.generator.generate_generation_report([doc])
            print(f"生成报告已保存: {report_file}")
    
    def run_all_examples(self):
        """运行所有示例"""
        print("🚀 开始运行智能文档生成示例\n")
        
        try:
            self.demonstrate_content_analysis()
            self.demonstrate_document_generation()
            self.demonstrate_content_validation()
            self.demonstrate_document_optimization()
            self.demonstrate_batch_processing()
            self.save_example_files()
            
            print("\n✅ 所有示例运行完成！")
            print("\n📁 生成的文件保存在: ./example_generated/")
            print("\n下一步建议:")
            print("1. 查看生成的示例文档")
            print("2. 尝试连接到真实的Confluence实例")
            print("3. 使用CLI工具: python docgen.py --help")
            
        except Exception as e:
            print(f"\n❌ 示例运行失败: {str(e)}")
            import traceback
            traceback.print_exc()

def main():
    """主函数"""
    print("智能文档生成器示例")
    print("=" * 50)
    print("这个示例展示了如何基于现有Confluence内容生成新的高质量文档")
    print("=" * 50)
    
    example = DocumentGenerationExample()
    example.run_all_examples()

if __name__ == '__main__':
    main()