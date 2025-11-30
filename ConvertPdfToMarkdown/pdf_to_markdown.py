import os
import re
import pdfplumber
import fitz  # PyMuPDF
import pandas as pd
from PIL import Image
import base64
from io import BytesIO
from typing import List, Dict, Optional, Tuple
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFToMarkdownConverter:
    """
    A comprehensive PDF to Markdown converter that extracts text, images, tables,
    preserves formatting, and handles various PDF elements.
    """
    
    def __init__(self, extract_images: bool = True, extract_tables: bool = True, 
                 images_dir: str = "images", embed_images: bool = False):
        """
        Initialize the PDF to Markdown converter.
        
        Args:
            extract_images (bool): Whether to extract images from PDF
            extract_tables (bool): Whether to extract and convert tables
            images_dir (str): Directory to save extracted images
            embed_images (bool): Whether to embed images as base64 in markdown
        """
        self.markdown_content = ""
        self.extract_images = extract_images
        self.extract_tables = extract_tables
        self.images_dir = images_dir
        self.embed_images = embed_images
        self.image_counter = 0
        self.table_counter = 0
        
        # Create images directory if needed
        if self.extract_images and not self.embed_images:
            os.makedirs(self.images_dir, exist_ok=True)
        
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from PDF file and convert to Markdown format.
        
        Args:
            pdf_path (str): Path to the PDF file
            
        Returns:
            str: Markdown formatted text
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
        markdown_content = []
        
        try:
            # Use PyMuPDF for image extraction and pdfplumber for text/tables
            pdf_doc = fitz.open(pdf_path) if self.extract_images else None
            
            with pdfplumber.open(pdf_path) as pdf:
                logger.info(f"Processing PDF with {len(pdf.pages)} pages")
                
                for page_num, page in enumerate(pdf.pages, 1):
                    logger.info(f"Processing page {page_num}")
                    
                    page_content = []
                    
                    # Add page separator for multi-page documents
                    if page_num > 1:
                        page_content.append(f"\n---\n*Page {page_num}*\n")
                    
                    # Extract images if enabled
                    if self.extract_images and pdf_doc:
                        images_md = self._extract_images_from_page(pdf_doc[page_num - 1], page_num)
                        if images_md:
                            page_content.extend(images_md)
                    
                    # Extract tables if enabled
                    if self.extract_tables:
                        tables_md = self._extract_tables_from_page(page, page_num)
                        if tables_md:
                            page_content.extend(tables_md)
                    
                    # Extract text from the page
                    text = page.extract_text()
                    if text:
                        # Process the text and convert to markdown
                        processed_text = self._process_page_text(text, page_num)
                        if processed_text.strip():
                            page_content.append(processed_text)
                    
                    if page_content:
                        markdown_content.extend(page_content)
            
            if pdf_doc:
                pdf_doc.close()
                        
        except Exception as e:
            logger.error(f"Error processing PDF: {str(e)}")
            raise
            
        return "\n\n".join(markdown_content)
    
    def _extract_images_from_page(self, page, page_num: int) -> List[str]:
        """
        Extract images from a PDF page using PyMuPDF.
        
        Args:
            page: PyMuPDF page object
            page_num (int): Page number
            
        Returns:
            List[str]: List of markdown image references
        """
        images_md = []
        
        try:
            image_list = page.get_images()
            
            for img_index, img in enumerate(image_list):
                try:
                    # Get image data
                    xref = img[0]
                    pix = fitz.Pixmap(page.parent, xref)
                    
                    # Skip if image is too small (likely decorative)
                    if pix.width < 50 or pix.height < 50:
                        pix = None
                        continue
                    
                    self.image_counter += 1
                    
                    if self.embed_images:
                        # Embed image as base64
                        img_data = pix.tobytes("png")
                        img_base64 = base64.b64encode(img_data).decode()
                        images_md.append(f"![Image {self.image_counter}](data:image/png;base64,{img_base64})")
                    else:
                        # Save image to file
                        img_filename = f"image_p{page_num}_{self.image_counter}.png"
                        img_path = os.path.join(self.images_dir, img_filename)
                        
                        if pix.n - pix.alpha < 4:  # GRAY or RGB
                            pix.save(img_path)
                        else:  # CMYK: convert to RGB first
                            pix1 = fitz.Pixmap(fitz.csRGB, pix)
                            pix1.save(img_path)
                            pix1 = None
                        
                        images_md.append(f"![Image {self.image_counter}]({self.images_dir}/{img_filename})")
                    
                    pix = None
                    
                except Exception as e:
                    logger.warning(f"Failed to extract image {img_index} from page {page_num}: {e}")
                    continue
                    
        except Exception as e:
            logger.warning(f"Failed to extract images from page {page_num}: {e}")
        
        return images_md
    
    def _extract_tables_from_page(self, page, page_num: int) -> List[str]:
        """
        Extract tables from a PDF page and convert to Markdown format.
        
        Args:
            page: pdfplumber page object
            page_num (int): Page number
            
        Returns:
            List[str]: List of markdown table strings
        """
        tables_md = []
        
        if not self.extract_tables:
            return tables_md
        
        try:
            # Use pdfplumber for table extraction
            tables = page.find_tables()
            
            for table_index, table in enumerate(tables):
                try:
                    # Extract table data
                    table_data = table.extract()
                    
                    if table_data and len(table_data) > 0:
                        # Convert to DataFrame for easier processing
                        df = pd.DataFrame(table_data[1:], columns=table_data[0] if table_data[0] else None)
                        
                        # Clean the DataFrame
                        df = df.dropna(how='all').fillna('')
                        
                        if not df.empty:
                            # Convert to Markdown
                            markdown_table = self._dataframe_to_markdown(df, f"Table {self.table_counter + 1}")
                            tables_md.append(f"\n{markdown_table}\n")
                            self.table_counter += 1
                            
                            logger.info(f"Extracted table {table_index+1} from page {page_num + 1}")
                        
                except Exception as e:
                    logger.warning(f"Failed to extract table {table_index+1} from page {page_num + 1}: {e}")
                    continue
                    
        except Exception as e:
            logger.warning(f"Table extraction failed for page {page_num + 1}: {e}")
        
        return tables_md
    
    def _dataframe_to_markdown(self, df: pd.DataFrame, table_title: str = "") -> str:
        """
        Convert a pandas DataFrame to Markdown table format.
        
        Args:
            df (pd.DataFrame): DataFrame to convert
            table_title (str): Title for the table
            
        Returns:
            str: Markdown formatted table
        """
        try:
            # Clean the data
            df = df.astype(str).replace('nan', '').replace('None', '')
            
            # Create table title
            markdown_parts = []
            if table_title:
                markdown_parts.append(f"### {table_title}")
                markdown_parts.append("")
            
            # Create header
            headers = [str(col).strip() for col in df.columns]
            if not any(headers):  # If no proper headers, use first row
                headers = [str(cell).strip() for cell in df.iloc[0]]
                df = df.iloc[1:]
            
            # Create markdown table
            header_row = "| " + " | ".join(headers) + " |"
            separator_row = "|" + "|".join([" --- " for _ in headers]) + "|"
            
            markdown_parts.append(header_row)
            markdown_parts.append(separator_row)
            
            # Add data rows
            for _, row in df.iterrows():
                cells = [str(cell).strip().replace('\n', ' ').replace('|', '\\|') for cell in row]
                data_row = "| " + " | ".join(cells) + " |"
                markdown_parts.append(data_row)
            
            return "\n".join(markdown_parts)
            
        except Exception as e:
            logger.warning(f"Failed to convert DataFrame to markdown: {e}")
            return f"### {table_title}\n\n*Table conversion failed*"
    
    def _process_page_text(self, text: str, page_num: int) -> str:
        """
        Process raw text from a PDF page and format it as Markdown.
        
        Args:
            text (str): Raw text from PDF page
            page_num (int): Page number
            
        Returns:
            str: Processed Markdown text
        """
        if not text.strip():
            return ""
            
        # Split text into lines
        lines = text.split('\n')
        processed_lines = []
        
        # Add page separator for multi-page documents
        if page_num > 1:
            processed_lines.append(f"\n---\n*Page {page_num}*\n")
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Process different types of content
            processed_line = self._format_line(line)
            processed_lines.append(processed_line)
            
        return "\n".join(processed_lines)
    
    def _format_line(self, line: str) -> str:
        """
        Format a single line based on its characteristics.
        
        Args:
            line (str): Single line of text
            
        Returns:
            str: Formatted Markdown line
        """
        # Skip empty lines
        if not line.strip():
            return ""
            
        # Detect and format headers (lines that are all caps or have specific patterns)
        if self._is_header(line):
            return f"## {line}"
            
        # Detect and format bullet points
        if self._is_bullet_point(line):
            return f"- {line.lstrip('•-*').strip()}"
            
        # Detect and format numbered lists
        if self._is_numbered_list(line):
            return line
            
        # Regular paragraph text
        return line
    
    def _is_header(self, line: str) -> bool:
        """
        Determine if a line should be treated as a header.
        
        Args:
            line (str): Line to check
            
        Returns:
            bool: True if line should be a header
        """
        # Check if line is all uppercase and reasonably short
        if line.isupper() and len(line) < 100:
            return True
            
        # Check for common header patterns
        header_patterns = [
            r'^[A-Z][A-Z\s]{2,50}$',  # All caps with spaces
            r'^\d+\.\s*[A-Z]',        # Numbered sections
            r'^Chapter\s+\d+',        # Chapter headings
            r'^Section\s+\d+',        # Section headings
        ]
        
        for pattern in header_patterns:
            if re.match(pattern, line):
                return True
                
        return False
    
    def _is_bullet_point(self, line: str) -> bool:
        """
        Determine if a line is a bullet point.
        
        Args:
            line (str): Line to check
            
        Returns:
            bool: True if line is a bullet point
        """
        bullet_patterns = [
            r'^[•\-\*]\s+',
            r'^\s*[•\-\*]\s+',
        ]
        
        for pattern in bullet_patterns:
            if re.match(pattern, line):
                return True
                
        return False
    
    def _is_numbered_list(self, line: str) -> bool:
        """
        Determine if a line is part of a numbered list.
        
        Args:
            line (str): Line to check
            
        Returns:
            bool: True if line is a numbered list item
        """
        numbered_patterns = [
            r'^\d+\.\s+',
            r'^\d+\)\s+',
            r'^[a-zA-Z]\.\s+',
            r'^[a-zA-Z]\)\s+',
        ]
        
        for pattern in numbered_patterns:
            if re.match(pattern, line):
                return True
                
        return False
    
    def convert_pdf_to_markdown(self, pdf_path: str, output_path: Optional[str] = None) -> str:
        """
        Convert PDF to Markdown and optionally save to file.
        
        Args:
            pdf_path (str): Path to input PDF file
            output_path (str, optional): Path to save Markdown file
            
        Returns:
            str: Markdown content
        """
        logger.info(f"Converting PDF: {pdf_path}")
        
        # Extract and convert text
        markdown_content = self.extract_text_from_pdf(pdf_path)
        
        # Save to file if output path is provided
        if output_path:
            self._save_markdown(markdown_content, output_path)
            logger.info(f"Markdown saved to: {output_path}")
        
        return markdown_content
    
    def _save_markdown(self, content: str, output_path: str) -> None:
        """
        Save Markdown content to file.
        
        Args:
            content (str): Markdown content
            output_path (str): Output file path
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            logger.error(f"Error saving Markdown file: {str(e)}")
            raise

def main():
    """
    Main function for testing the converter.
    """
    converter = PDFToMarkdownConverter()
    
    # Example usage
    pdf_file = "example.pdf"  # Replace with actual PDF file path
    output_file = "output.md"
    
    if os.path.exists(pdf_file):
        try:
            markdown_content = converter.convert_pdf_to_markdown(pdf_file, output_file)
            print("Conversion completed successfully!")
            print(f"Output saved to: {output_file}")
        except Exception as e:
            print(f"Error during conversion: {str(e)}")
    else:
        print(f"PDF file not found: {pdf_file}")
        print("Please provide a valid PDF file path.")

if __name__ == "__main__":
    main()