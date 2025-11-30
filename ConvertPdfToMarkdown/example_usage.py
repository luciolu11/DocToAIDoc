#!/usr/bin/env python3
"""
Example usage script for PDF to Markdown Converter.
This script demonstrates various ways to use the converter.
"""

import os
from pathlib import Path
from pdf_to_markdown import PDFToMarkdownConverter

def example_basic_conversion():
    """
    Example 1: Basic PDF to Markdown conversion
    """
    print("=== Example 1: Basic Conversion ===")
    
    converter = PDFToMarkdownConverter()
    
    # Example PDF file (you would replace this with an actual PDF)
    pdf_file = "sample.pdf"
    output_file = "sample_output.md"
    
    if os.path.exists(pdf_file):
        try:
            # Convert PDF to Markdown
            markdown_content = converter.convert_pdf_to_markdown(pdf_file, output_file)
            
            print(f"✅ Successfully converted {pdf_file} to {output_file}")
            print(f"📊 Content length: {len(markdown_content)} characters")
            
            # Show preview of content
            print("\n--- Content Preview ---")
            print(markdown_content[:300] + "..." if len(markdown_content) > 300 else markdown_content)
            
        except Exception as e:
            print(f"❌ Error: {e}")
    else:
        print(f"📄 Sample PDF file '{pdf_file}' not found.")
        print("   Please add a PDF file to test the conversion.")

def example_text_extraction_only():
    """
    Example 2: Extract text without saving to file
    """
    print("\n=== Example 2: Text Extraction Only ===")
    
    converter = PDFToMarkdownConverter()
    pdf_file = "sample.pdf"
    
    if os.path.exists(pdf_file):
        try:
            # Extract text only (no file output)
            text = converter.extract_text_from_pdf(pdf_file)
            
            print(f"✅ Successfully extracted text from {pdf_file}")
            print(f"📊 Extracted text length: {len(text)} characters")
            
            # Show preview
            print("\n--- Text Preview ---")
            print(text[:200] + "..." if len(text) > 200 else text)
            
        except Exception as e:
            print(f"❌ Error: {e}")
    else:
        print(f"📄 Sample PDF file '{pdf_file}' not found.")

def example_batch_processing():
    """
    Example 3: Process multiple PDF files
    """
    print("\n=== Example 3: Batch Processing ===")
    
    # Create a sample directory structure
    sample_dir = Path("sample_pdfs")
    output_dir = Path("markdown_output")
    
    print(f"📁 Looking for PDF files in: {sample_dir}")
    
    if sample_dir.exists():
        pdf_files = list(sample_dir.glob("*.pdf"))
        
        if pdf_files:
            print(f"📄 Found {len(pdf_files)} PDF file(s)")
            
            # Create output directory
            output_dir.mkdir(exist_ok=True)
            
            converter = PDFToMarkdownConverter()
            
            for pdf_file in pdf_files:
                try:
                    output_file = output_dir / f"{pdf_file.stem}.md"
                    
                    print(f"🔄 Converting: {pdf_file.name}")
                    
                    converter.convert_pdf_to_markdown(str(pdf_file), str(output_file))
                    
                    print(f"✅ Saved: {output_file}")
                    
                except Exception as e:
                    print(f"❌ Failed to convert {pdf_file.name}: {e}")
        else:
            print("📄 No PDF files found in the sample directory.")
    else:
        print(f"📁 Directory '{sample_dir}' not found.")
        print("   Create this directory and add PDF files to test batch processing.")

def example_custom_processing():
    """
    Example 4: Custom text processing
    """
    print("\n=== Example 4: Custom Processing ===")
    
    class CustomPDFConverter(PDFToMarkdownConverter):
        """
        Custom converter with additional processing
        """
        
        def _format_line(self, line: str) -> str:
            """
            Override the line formatting with custom logic
            """
            # Call parent method first
            formatted_line = super()._format_line(line)
            
            # Add custom processing
            # Example: Convert all caps words to bold
            import re
            formatted_line = re.sub(r'\b[A-Z]{3,}\b', r'**\g<0>**', formatted_line)
            
            return formatted_line
    
    # Use custom converter
    converter = CustomPDFConverter()
    pdf_file = "sample.pdf"
    
    if os.path.exists(pdf_file):
        try:
            text = converter.extract_text_from_pdf(pdf_file)
            print(f"✅ Custom processing completed")
            print(f"📊 Processed text length: {len(text)} characters")
            
            # Show preview
            print("\n--- Custom Processed Preview ---")
            print(text[:200] + "..." if len(text) > 200 else text)
            
        except Exception as e:
            print(f"❌ Error: {e}")
    else:
        print(f"📄 Sample PDF file '{pdf_file}' not found.")

def create_sample_structure():
    """
    Create sample directory structure for testing
    """
    print("\n=== Setting Up Sample Structure ===")
    
    # Create directories
    Path("sample_pdfs").mkdir(exist_ok=True)
    Path("markdown_output").mkdir(exist_ok=True)
    
    print("📁 Created sample directories:")
    print("   - sample_pdfs/     (place your PDF files here)")
    print("   - markdown_output/ (converted Markdown files will be saved here)")

def main():
    """
    Run all examples
    """
    print("🚀 PDF to Markdown Converter - Example Usage")
    print("=" * 50)
    
    # Set up sample structure
    create_sample_structure()
    
    # Run examples
    example_basic_conversion()
    example_text_extraction_only()
    example_batch_processing()
    example_custom_processing()
    
    print("\n" + "=" * 50)
    print("✨ Examples completed!")
    print("\n💡 Tips:")
    print("   - Add PDF files to the 'sample_pdfs' directory to test")
    print("   - Check the 'markdown_output' directory for results")
    print("   - Use the CLI for easier command-line usage: python cli.py --help")

if __name__ == "__main__":
    main()