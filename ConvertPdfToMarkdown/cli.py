#!/usr/bin/env python3
"""
Command-line interface for PDF to Markdown converter.
"""

import click
import os
import sys
from pathlib import Path
from pdf_to_markdown import PDFToMarkdownConverter

@click.command()
@click.argument('input_pdf', type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option(
    '-o', '--output', 
    type=click.Path(dir_okay=False, path_type=Path),
    help='Output Markdown file path. If not specified, uses input filename with .md extension.'
)
@click.option(
    '--no-images',
    is_flag=True,
    help='Disable image extraction from PDF.'
)
@click.option(
    '--no-tables',
    is_flag=True,
    help='Disable table extraction and conversion.'
)
@click.option(
    '--images-dir',
    type=str,
    default='images',
    help='Directory to save extracted images (default: images).'
)
@click.option(
    '--embed-images',
    is_flag=True,
    help='Embed images as base64 in markdown instead of saving as files.'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='Enable verbose output.'
)
@click.version_option(version='2.0.0', prog_name='PDF to Markdown Converter')
def convert(input_pdf, output, no_images, no_tables, images_dir, embed_images, verbose):
    """
    Convert PDF files to Markdown format with support for images and tables.
    
    INPUT_PDF: Path to the PDF file to convert.
    """
    if verbose:
        click.echo(f"Converting PDF: {input_pdf}")
        click.echo(f"Images extraction: {'disabled' if no_images else 'enabled'}")
        click.echo(f"Tables extraction: {'disabled' if no_tables else 'enabled'}")
        if not no_images:
            click.echo(f"Images handling: {'embedded as base64' if embed_images else f'saved to {images_dir}/'}")
    
    # Determine output path
    if not output:
        output = input_pdf.with_suffix('.md')
    
    # Ensure output directory exists
    output.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        # Initialize converter with options
        converter = PDFToMarkdownConverter(
            extract_images=not no_images,
            extract_tables=not no_tables,
            images_dir=images_dir,
            embed_images=embed_images
        )
        
        # Convert PDF to Markdown
        markdown_content = converter.convert_pdf_to_markdown(
            str(input_pdf), 
            str(output)
        )
        
        # Success message
        click.echo(f"✅ Successfully converted PDF to Markdown!")
        click.echo(f"📄 Input:  {input_pdf}")
        click.echo(f"📝 Output: {output}")
        click.echo(f"📊 Content length: {len(markdown_content)} characters")
        
        # Show extraction statistics
        if not no_images:
            click.echo(f"🖼️  Images extracted: {converter.image_counter}")
        if not no_tables:
            click.echo(f"📋 Tables extracted: {converter.table_counter}")
        
        if verbose:
            click.echo("\n--- Preview (first 300 characters) ---")
            click.echo(markdown_content[:300] + "..." if len(markdown_content) > 300 else markdown_content)
        
    except FileNotFoundError as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"❌ Conversion failed: {e}", err=True)
        sys.exit(1)

@click.group()
def cli():
    """PDF to Markdown Converter - Convert PDF documents to Markdown format with image and table support."""
    pass

@cli.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option(
    '--output-dir', '-o',
    type=click.Path(file_okay=False, path_type=Path),
    help='Output directory for Markdown files. Defaults to same as input directory.'
)
@click.option(
    '--recursive', '-r',
    is_flag=True,
    help='Process PDF files recursively in subdirectories.'
)
@click.option(
    '--no-images',
    is_flag=True,
    help='Disable image extraction from PDF.'
)
@click.option(
    '--no-tables',
    is_flag=True,
    help='Disable table extraction and conversion.'
)
@click.option(
    '--images-dir',
    type=str,
    default='images',
    help='Directory to save extracted images (default: images).'
)
@click.option(
    '--embed-images',
    is_flag=True,
    help='Embed images as base64 in markdown instead of saving as files.'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='Enable verbose output.'
)
def batch(directory, output_dir, recursive, no_images, no_tables, images_dir, embed_images, verbose):
    """
    Convert multiple PDF files in a directory to Markdown with image and table support.
    
    DIRECTORY: Directory containing PDF files to convert.
    """
    if not output_dir:
        output_dir = directory
    
    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find PDF files
    pattern = "**/*.pdf" if recursive else "*.pdf"
    pdf_files = list(directory.glob(pattern))
    
    if not pdf_files:
        click.echo(f"❌ No PDF files found in {directory}")
        return
    
    click.echo(f"📁 Found {len(pdf_files)} PDF file(s) to convert")
    if verbose:
        click.echo(f"Images extraction: {'disabled' if no_images else 'enabled'}")
        click.echo(f"Tables extraction: {'disabled' if no_tables else 'enabled'}")
        if not no_images:
            click.echo(f"Images handling: {'embedded as base64' if embed_images else f'saved to {images_dir}/'}")
    
    successful_conversions = 0
    failed_conversions = 0
    total_images = 0
    total_tables = 0
    
    for pdf_file in pdf_files:
        try:
            # Determine output path
            relative_path = pdf_file.relative_to(directory)
            output_file = output_dir / relative_path.with_suffix('.md')
            
            # Ensure output subdirectory exists
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            if verbose:
                click.echo(f"Converting: {pdf_file}")
            
            # Initialize converter with options
            converter = PDFToMarkdownConverter(
                extract_images=not no_images,
                extract_tables=not no_tables,
                images_dir=str(output_file.parent / images_dir),
                embed_images=embed_images
            )
            
            # Convert PDF to Markdown
            converter.convert_pdf_to_markdown(str(pdf_file), str(output_file))
            
            successful_conversions += 1
            total_images += converter.image_counter
            total_tables += converter.table_counter
            
            status_parts = [f"{pdf_file.name} → {output_file.name}"]
            if not no_images and converter.image_counter > 0:
                status_parts.append(f"🖼️ {converter.image_counter}")
            if not no_tables and converter.table_counter > 0:
                status_parts.append(f"📋 {converter.table_counter}")
            
            click.echo(f"✅ {' '.join(status_parts)}")
            
        except Exception as e:
            failed_conversions += 1
            click.echo(f"❌ Failed to convert {pdf_file.name}: {e}", err=True)
    
    # Summary
    click.echo(f"\n📊 Conversion Summary:")
    click.echo(f"   ✅ Successful: {successful_conversions}")
    click.echo(f"   ❌ Failed: {failed_conversions}")
    if not no_images:
        click.echo(f"   🖼️  Total images extracted: {total_images}")
    if not no_tables:
        click.echo(f"   📋 Total tables extracted: {total_tables}")
    click.echo(f"   📁 Output directory: {output_dir}")

# Add the convert command to the CLI group
cli.add_command(convert)

if __name__ == '__main__':
    cli()