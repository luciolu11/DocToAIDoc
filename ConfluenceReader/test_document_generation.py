#!/usr/bin/env python3
"""
简单的文档生成测试 - 验证模块功能
"""

import sys
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_document_generator():
    """测试文档生成器"""
    print("测试文档生成器...")
    
    try:
        from document_generator import ConfluenceDocumentGenerator, DocumentType
        
        # 创建生成器实例
        generator = ConfluenceDocumentGenerator(output_dir="./test_generated")
        
        # 创建示例源内容
        source_content = [
            {
                "id": "test_1",
                "title": "测试API文档",
                "content": "这是一个测试API文档，包含一些技术内容。",
                "space_key": "TEST",
                "version": 1,
                "created_date": "2024-01-01T10:00:00Z",
                "modified_date": "2024-01-01T10:00:00Z",
                "author": "测试用户"
            }
        ]
        
        # 分析内容
        analysis = generator.analyze_existing_content(source_content)
        print(f"✓ 内容分析完成，发现 {len(analysis['topics'])} 个主题")
        
        # 生成文档
        document = generator.generate_document(
            source_content=source_content,
            document_type=DocumentType.TECHNICAL_GUIDE,
            title="API开发指南",
            space_key="TEST"
        )
        
        print(f"✓ 文档生成完成: {document.title}")
        print(f"  质量评分: {document.quality_score:.2f}")
        print(f"  字数: {len(document.content.split())}")
        
        # 保存文档
        md_file = generator.save_generated_document(document, "markdown")
        print(f"✓ 文档已保存: {md_file}")
        
        return True
        
    except Exception as e:
        print(f"✗ 文档生成器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_content_analyzer():
    """测试内容分析器"""
    print("\n测试内容分析器...")
    
    try:
        from content_analyzer import ContentAnalyzer
        
        analyzer = ContentAnalyzer()
        
        # 测试内容
        test_content = """
        # API使用指南
        
        本文档描述了API的使用方法和最佳实践。
        
        ## 认证方式
        使用OAuth 2.0进行身份验证，支持Bearer Token。
        
        ## 代码示例
        ```python
        import requests
        
        def call_api():
            return requests.get('https://api.example.com')
        ```
        """
        
        # 分析内容
        analysis = analyzer.analyze_content("API使用指南", test_content)
        
        print(f"✓ 内容分析完成")
        print(f"  质量评分: {analysis.overall_score:.1f}/100")
        print(f"  质量等级: {analysis.quality_level.value}")
        print(f"  发现的问题: {len(analysis.issues)} 个")
        print(f"  优点: {len(analysis.strengths)} 项")
        
        return True
        
    except Exception as e:
        print(f"✗ 内容分析器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_content_validator():
    """测试内容验证器"""
    print("\n测试内容验证器...")
    
    try:
        from content_validator import ContentValidator, ValidationLevel
        
        validator = ContentValidator(validation_level=ValidationLevel.STANDARD)
        
        # 测试内容
        test_content = """
        # 技术文档示例
        
        这是一个技术文档的示例内容。
        
        ## 主要内容
        
        文档包含了一些技术术语如API、数据库、算法等。
        
        ### 代码示例
        
        ```python
        def example():
            return "Hello World"
        ```
        
        ## 注意事项
        
        - 第一点注意事项
        - 第二点注意事项
        - 第三点注意事项
        """
        
        # 验证内容
        validation_result = validator.validate_content(
            title="技术文档示例",
            content=test_content,
            document_type="technical_guide"
        )
        
        print(f"✓ 内容验证完成")
        print(f"  总体评分: {validation_result.overall_score:.1f}/100")
        print(f"  是否有效: {'通过' if validation_result.is_valid else '未通过'}")
        print(f"  发现问题: {len(validation_result.issues)} 个")
        
        return True
        
    except Exception as e:
        print(f"✗ 内容验证器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_confluence_publisher():
    """测试Confluence发布器"""
    print("\n测试Confluence发布器...")
    
    try:
        from confluence_publisher import ConfluenceDocumentPublisher
        from document_generator import GeneratedDocument, DocumentType
        
        # 创建模拟的API客户端
        class MockAPIClient:
            def __init__(self):
                self.base_url = "https://test.atlassian.net/wiki"
            
            def _make_request(self, method, endpoint, data=None):
                # 模拟API响应
                if method == 'POST' and endpoint == '/content':
                    return {"id": "12345", "title": data.get("title", "")}
                return {"id": "12345"}
        
        # 创建发布器
        mock_client = MockAPIClient()
        publisher = ConfluenceDocumentPublisher(mock_client)
        
        # 创建测试文档
        doc = GeneratedDocument(
            title="测试文档",
            content="# 测试内容\n\n这是一个测试文档。",
            document_type=DocumentType.TECHNICAL_GUIDE,
            space_key="TEST"
        )
        
        # 转换为Confluence格式
        confluence_content = publisher.convert_to_confluence_storage_format(doc.content)
        print(f"✓ Confluence格式转换完成")
        print(f"  转换后内容长度: {len(confluence_content)} 字符")
        
        # 创建页面数据
        page_data = publisher.create_confluence_page_data(doc)
        print(f"✓ Confluence页面数据创建完成")
        print(f"  页面标题: {page_data.get('title', 'N/A')}")
        print(f"  空间密钥: {page_data.get('space', {}).get('key', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"✗ Confluence发布器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🔧 智能文档生成模块测试")
    print("=" * 50)
    
    # 运行所有测试
    tests = [
        test_document_generator,
        test_content_analyzer,
        test_content_validator,
        test_confluence_publisher
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n{'='*50}")
    print(f"测试结果: {passed}/{total} 个测试通过")
    
    if passed == total:
        print("✅ 所有模块功能正常！")
        print("\n下一步:")
        print("1. 运行完整示例: python document_generation_example.py")
        print("2. 使用CLI工具: python docgen.py --help")
        print("3. 连接到真实Confluence环境进行测试")
    else:
        print("❌ 部分测试失败，请检查错误信息")
    
    return 0 if passed == total else 1

if __name__ == '__main__':
    sys.exit(main())