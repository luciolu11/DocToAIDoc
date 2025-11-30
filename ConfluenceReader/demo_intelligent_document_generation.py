#!/usr/bin/env python3
"""
智能文档生成演示 - 完整工作流展示
"""

import json
from pathlib import Path
from document_generator import ConfluenceDocumentGenerator, DocumentType
from content_analyzer import ContentAnalyzer
from content_validator import ContentValidator, ValidationLevel

def demonstrate_complete_workflow():
    """演示完整的智能文档生成工作流"""
    
    print("🚀 智能文档生成工作流演示")
    print("=" * 60)
    
    # 第一步：准备示例源内容
    print("\n📋 第一步：准备源内容")
    print("-" * 40)
    
    source_content = [
        {
            "id": "api_auth_001",
            "title": "用户认证API实现",
            "content": """
            # 用户认证API
            
            ## 概述
            用户认证API提供了完整的用户身份验证功能，包括登录、注册、令牌刷新等。
            
            ## 认证流程
            1. 用户提交用户名和密码
            2. 系统验证用户凭证
            3. 生成JWT访问令牌
            4. 返回认证结果和令牌
            
            ## 技术实现
            使用Spring Security框架，结合JWT令牌机制实现无状态认证。
            
            ## 代码示例
            ```java
            @PostMapping("/api/auth/login")
            public ResponseEntity<AuthResponse> login(@RequestBody LoginRequest request) {
                Authentication authentication = authenticationManager.authenticate(
                    new UsernamePasswordAuthenticationToken(request.getUsername(), request.getPassword())
                );
                String token = jwtUtils.generateToken(authentication);
                return ResponseEntity.ok(new AuthResponse(token));
            }
            ```
            
            ## 安全措施
            - 密码使用BCrypt加密
            - JWT令牌设置过期时间
            - 支持令牌刷新机制
            - 实现防暴力破解保护
            """,
            "space_key": "BACKEND",
            "version": 1,
            "created_date": "2024-01-15T10:00:00Z",
            "modified_date": "2024-01-15T10:00:00Z",
            "author": "张三"
        },
        {
            "id": "api_error_002",
            "title": "API错误处理最佳实践",
            "content": """
            # API错误处理最佳实践
            
            ## 错误分类
            将API错误分为以下几类：
            - 客户端错误 (4xx)
            - 服务器错误 (5xx)
            - 业务逻辑错误
            
            ## 统一错误响应格式
            ```json
            {
              "error": {
                "code": "USER_NOT_FOUND",
                "message": "用户不存在",
                "details": {
                  "userId": "12345"
                }
              }
            }
            ```
            
            ## 异常处理策略
            1. 全局异常处理器
            2. 自定义业务异常
            3. 错误码标准化
            4. 日志记录和监控
            
            ## 常见错误码定义
            - 400: 请求参数错误
            - 401: 未认证
            - 403: 权限不足
            - 404: 资源不存在
            - 500: 服务器内部错误
            """,
            "space_key": "BACKEND",
            "version": 2,
            "created_date": "2024-01-16T14:30:00Z",
            "modified_date": "2024-01-16T14:30:00Z",
            "author": "李四"
        },
        {
            "id": "api_performance_003",
            "title": "API性能优化指南",
            "content": """
            # API性能优化指南
            
            ## 数据库优化
            - 使用索引优化查询
            - 避免N+1查询问题
            - 合理使用缓存
            - 数据库连接池配置
            
            ## 接口设计优化
            - 减少不必要的字段返回
            - 支持批量操作
            - 实现数据分页
            - 异步处理耗时操作
            
            ## 缓存策略
            1. Redis缓存热点数据
            2. CDN缓存静态资源
            3. 应用级缓存
            4. 数据库查询缓存
            
            ## 监控和度量
            - API响应时间监控
            - 错误率统计
            - 吞吐量度量
            - 资源使用率监控
            """,
            "space_key": "BACKEND",
            "version": 1,
            "created_date": "2024-01-17T09:15:00Z",
            "modified_date": "2024-01-17T09:15:00Z",
            "author": "王五"
        }
    ]
    
    print(f"✅ 准备了 {len(source_content)} 个源文档")
    for content in source_content:
        print(f"  - {content['title']} (by {content['author']})")
    
    # 第二步：内容分析
    print("\n🔍 第二步：分析源内容")
    print("-" * 40)
    
    analyzer = ContentAnalyzer()
    generator = ConfluenceDocumentGenerator(output_dir="./demo_generated")
    
    # 分析整体内容
    overall_analysis = generator.analyze_existing_content(source_content)
    
    print(f"📊 分析结果:")
    print(f"  发现主题: {len(overall_analysis['topics'])}")
    print(f"  内容空白: {len(overall_analysis['gaps'])}")
    print(f"  生成机会: {len(overall_analysis['opportunities'])}")
    
    # 显示热门主题
    if overall_analysis['topics']:
        print(f"  热门主题:")
        for topic, count in sorted(overall_analysis['topics'].items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"    - {topic}: {count} 次")
    
    # 第三步：生成文档计划
    print("\n📝 第三步：制定文档生成计划")
    print("-" * 40)
    
    generation_plan = [
        {
            "document_type": "api_documentation",
            "title": "后端API开发完整指南",
            "space_key": "BACKEND_GUIDE",
            "filter_criteria": {
                "keywords": ["API", "后端"]
            }
        },
        {
            "document_type": "best_practices",
            "title": "API设计与实现最佳实践",
            "space_key": "BACKEND_GUIDE",
            "filter_criteria": {
                "keywords": ["最佳实践", "设计"]
            }
        },
        {
            "document_type": "technical_guide",
            "title": "API性能优化完整手册",
            "space_key": "BACKEND_GUIDE",
            "filter_criteria": {
                "keywords": ["性能", "优化"]
            }
        }
    ]
    
    print(f"📋 生成计划:")
    for plan in generation_plan:
        print(f"  - {plan['title']} ({plan['document_type']})")
    
    # 第四步：生成文档
    print("\n⚙️ 第四步：生成新文档")
    print("-" * 40)
    
    generated_docs = generator.generate_batch_documents(source_content, generation_plan)
    
    print(f"✅ 成功生成 {len(generated_docs)} 个文档:")
    for doc in generated_docs:
        print(f"  - {doc.title}")
        print(f"    质量评分: {doc.quality_score:.2f}/1.0")
        print(f"    字数: {len(doc.content.split())}")
        print(f"    源文档数: {len(doc.source_pages)}")
    
    # 第五步：内容验证
    print("\n🔍 第五步：验证生成内容")
    print("-" * 40)
    
    validator = ContentValidator(validation_level=ValidationLevel.STANDARD)
    
    validation_results = []
    for doc in generated_docs:
        print(f"\n验证文档: {doc.title}")
        
        result = validator.validate_content(
            title=doc.title,
            content=doc.content,
            document_type=doc.document_type.value
        )
        
        validation_results.append(result)
        
        print(f"  总体评分: {result.overall_score:.1f}/100")
        print(f"  验证结果: {'✅ 通过' if result.is_valid else '❌ 需要改进'}")
        print(f"  发现问题: {len(result.issues)} 个")
        
        if result.quality_metrics:
            print(f"  质量指标:")
            for metric, score in result.quality_metrics.items():
                print(f"    - {metric}: {score:.1f}/100")
        
        if result.issues:
            # 显示主要问题
            top_issues = sorted(result.issues, key=lambda x: x.severity, reverse=True)[:3]
            print(f"  主要问题:")
            for issue in top_issues:
                print(f"    - [{issue.severity}/5] {issue.description}")
    
    # 第六步：保存文档
    print("\n💾 第六步：保存生成的文档")
    print("-" * 40)
    
    saved_files = []
    for doc in generated_docs:
        # 保存为Markdown格式
        md_file = generator.save_generated_document(doc, "markdown")
        saved_files.append(md_file)
        print(f"  ✅ Markdown: {Path(md_file).name}")
        
        # 保存为JSON格式（包含元数据）
        json_file = generator.save_generated_document(doc, "json")
        saved_files.append(json_file)
        print(f"  ✅ JSON: {Path(json_file).name}")
        
        # 保存为HTML格式
        html_file = generator.save_generated_document(doc, "html")
        saved_files.append(html_file)
        print(f"  ✅ HTML: {Path(html_file).name}")
    
    # 第七步：生成报告
    print("\n📊 第七步：生成综合报告")
    print("-" * 40)
    
    # 生成生成报告
    report_file = generator.generate_generation_report(generated_docs)
    print(f"✅ 生成报告已保存: {Path(report_file).name}")
    
    # 生成验证汇总报告
    validation_summary = {
        "total_documents": len(generated_docs),
        "valid_documents": sum(1 for r in validation_results if r.is_valid),
        "average_score": sum(r.overall_score for r in validation_results) / len(validation_results),
        "validation_date": datetime.now().isoformat()
    }
    
    summary_file = Path("./demo_generated") / f"validation_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(validation_summary, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 验证汇总报告已保存: {summary_file.name}")
    
    # 最终总结
    print("\n🎉 演示完成！")
    print("=" * 60)
    
    avg_quality = sum(doc.quality_score for doc in generated_docs) / len(generated_docs)
    avg_validation = sum(r.overall_score for r in validation_results) / len(validation_results)
    
    print(f"📈 生成质量:")
    print(f"  平均生成质量评分: {avg_quality:.2f}/1.0")
    print(f"  平均验证评分: {avg_validation:.1f}/100")
    print(f"  验证通过率: {sum(1 for r in validation_results if r.is_valid)}/{len(validation_results)}")
    
    print(f"\n📁 输出文件:")
    print(f"  生成文档: {len(generated_docs)} 个")
    print(f"  保存文件: {len(saved_files)} 个")
    print(f"  报告文件: 2 个")
    
    print(f"\n📂 文件位置: ./demo_generated/")
    print(f"\n✨ 你可以查看生成的文档，并根据需要进行发布或进一步优化！")

if __name__ == '__main__':
    demonstrate_complete_workflow()