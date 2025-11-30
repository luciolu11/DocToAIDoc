# PDF to Markdown Converter

A powerful Python tool that converts PDF documents to Markdown format with advanced support for **images** and **tables** extraction.

## ✨ Features

- **Text Extraction**: Convert PDF text content to clean Markdown format
- **Image Processing**: Extract and handle images from PDFs
  - Save images as separate files
  - Embed images as base64 directly in Markdown
  - Support for various image formats (PNG, JPEG, etc.)
- **Table Detection**: Automatically detect and convert tables to Markdown format
- **Smart Formatting**: Preserve document structure including headers, lists, and paragraphs
- **Command Line Interface**: Easy-to-use CLI for single files and batch processing
- **Python API**: Programmatic access for integration into other projects
- **Flexible Output**: Customizable output paths and directory structures

## 🚀 Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd ConvertPdfToMarkdown
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## 📋 Dependencies

The tool requires the following Python packages:
- `PyPDF2` - Basic PDF text extraction
- `pdfplumber` - Advanced PDF parsing and table detection
- `pymupdf` (fitz) - High-quality image extraction
- `camelot-py[cv]` - Advanced table extraction
- `Pillow` - Image processing
- `pandas` - Data manipulation for tables
- `tabulate` - Table formatting
- `opencv-python` - Computer vision for table detection
- `click` - Command line interface
- `markdown` - Markdown processing

## 🛠️ Usage

### Command Line Interface

#### Single File Conversion

Basic conversion:
```bash
python cli.py convert document.pdf
```

With image and table extraction:
```bash
python cli.py convert document.pdf -o output.md --verbose
```

Disable image extraction:
```bash
python cli.py convert document.pdf --no-images
```

Disable table extraction:
```bash
python cli.py convert document.pdf --no-tables
```

Embed images as base64:
```bash
python cli.py convert document.pdf --embed-images
```

Custom images directory:
```bash
python cli.py convert document.pdf --images-dir my_images
```

#### Batch Processing

Convert all PDFs in a directory:
```bash
python cli.py batch /path/to/pdf/directory
```

Recursive processing with custom output:
```bash
python cli.py batch /path/to/pdf/directory -o /path/to/output --recursive --verbose
```

Batch processing with image options:
```bash
python cli.py batch /path/to/pdf/directory --embed-images --no-tables
```

#### CLI Options

**Single File Options:**
- `-o, --output`: Output Markdown file path
- `--no-images`: Disable image extraction
- `--no-tables`: Disable table extraction
- `--images-dir`: Directory to save images (default: 'images')
- `--embed-images`: Embed images as base64 in Markdown
- `-v, --verbose`: Enable verbose output

**Batch Processing Options:**
- `--output-dir, -o`: Output directory for Markdown files
- `--recursive, -r`: Process subdirectories recursively
- `--no-images`: Disable image extraction
- `--no-tables`: Disable table extraction
- `--images-dir`: Directory to save images
- `--embed-images`: Embed images as base64
- `-v, --verbose`: Enable verbose output

### Python API

#### Basic Usage

```python
from pdf_to_markdown import PDFToMarkdownConverter

# Initialize converter with default settings
converter = PDFToMarkdownConverter()

# Convert PDF to Markdown
markdown_content = converter.convert_pdf_to_markdown('input.pdf', 'output.md')
print(f"Converted content length: {len(markdown_content)} characters")
```

#### Advanced Usage with Images and Tables

```python
from pdf_to_markdown import PDFToMarkdownConverter

# Initialize converter with image and table extraction
converter = PDFToMarkdownConverter(
    extract_images=True,
    extract_tables=True,
    images_dir='extracted_images',
    embed_images=False  # Save images as files
)

# Convert PDF
markdown_content = converter.convert_pdf_to_markdown('document.pdf', 'output.md')

# Check extraction statistics
print(f"Images extracted: {converter.image_counter}")
print(f"Tables extracted: {converter.table_counter}")
```

#### Embed Images as Base64

```python
from pdf_to_markdown import PDFToMarkdownConverter

# Embed images directly in Markdown
converter = PDFToMarkdownConverter(
    extract_images=True,
    embed_images=True  # Images will be base64 encoded
)

markdown_content = converter.convert_pdf_to_markdown('document.pdf', 'output.md')
```

#### Extract Only Text

```python
from pdf_to_markdown import PDFToMarkdownConverter

# Text-only extraction
converter = PDFToMarkdownConverter(
    extract_images=False,
    extract_tables=False
)

text_content = converter.extract_text_from_pdf('document.pdf')
```

## 📄 Output Format

The converter generates clean Markdown with the following features:

### Text Formatting
- Headers (H1-H6) based on font size and formatting
- **Bold** and *italic* text preservation
- Bullet points and numbered lists
- Paragraph breaks and spacing

### Image Handling
- **File Mode**: Images saved as separate files with references
  ```markdown
  ![Image 1](images/page_1_image_1.png)
  ```
- **Embedded Mode**: Images embedded as base64
  ```markdown
  ![Image 1](data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...)
  ```

### Table Formatting
Tables are converted to standard Markdown format:
```markdown
| Column 1 | Column 2 | Column 3 |
|----------|----------|----------|
| Data 1   | Data 2   | Data 3   |
| Data 4   | Data 5   | Data 6   |
```

## 📁 Project Structure

```
ConvertPdfToMarkdown/
├── pdf_to_markdown.py    # Core converter class
├── cli.py               # Command-line interface
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── example_usage.py    # Usage examples
```

## 🔧 Configuration Options

The `PDFToMarkdownConverter` class supports the following initialization parameters:

- `extract_images` (bool): Enable/disable image extraction (default: True)
- `extract_tables` (bool): Enable/disable table extraction (default: True)
- `images_dir` (str): Directory to save extracted images (default: 'images')
- `embed_images` (bool): Embed images as base64 instead of files (default: False)

## 📊 Supported PDF Types

The converter works best with:
- ✅ Text-based PDFs (created from Word, LaTeX, etc.)
- ✅ PDFs with embedded images
- ✅ PDFs containing tables and structured data
- ✅ Multi-page documents
- ✅ PDFs with various fonts and formatting

## ⚠️ Limitations

- **Scanned PDFs**: OCR is not included; scanned documents may not convert well
- **Complex Layouts**: Very complex multi-column layouts may need manual adjustment
- **Image Quality**: Extracted image quality depends on the original PDF
- **Table Detection**: Complex or poorly formatted tables may not be detected accurately
- **Font Preservation**: Specific fonts are not preserved in Markdown output

## 🐛 Troubleshooting

### Common Issues

1. **Missing Dependencies**
   ```bash
   pip install --upgrade -r requirements.txt
   ```

2. **Image Extraction Fails**
   - Ensure `pymupdf` is properly installed
   - Check if PDF contains extractable images
   - Try with `--embed-images` option

3. **Table Detection Issues**
   - Install `camelot-py[cv]` with all dependencies
   - Some tables may require manual formatting
   - Try disabling table extraction with `--no-tables`

4. **Memory Issues with Large PDFs**
   - Process pages individually
   - Disable image extraction for text-only conversion
   - Use batch processing for multiple files

### Performance Tips

- Use `--no-images` for faster text-only conversion
- Use `--embed-images` to avoid file system operations
- Process large batches with `--verbose` to monitor progress

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🆕 Version History

- **v2.0.0**: Added image and table extraction support
- **v1.0.0**: Initial release with basic text conversion

---

**Happy Converting! 🎉**