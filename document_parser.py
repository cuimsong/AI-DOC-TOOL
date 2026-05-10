import os
import fitz
from docx import Document
from pptx import Presentation
import openpyxl
from bs4 import BeautifulSoup
import markdown

class DocumentParser:
    @staticmethod
    def parse_word(file_path):
        try:
            doc = Document(file_path)
            content = []
            
            for para in doc.paragraphs:
                if para.text.strip():
                    content.append(para.text)
            
            for table in doc.tables:
                content.append("\n--- 表格 ---\n")
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    content.append(" | ".join(row_data))
                content.append("\n")
            
            return "\n".join(content)
        except Exception as e:
            return f"解析Word文档出错: {str(e)}"
    
    @staticmethod
    def parse_excel(file_path):
        try:
            wb = openpyxl.load_workbook(file_path, read_only=True)
            content = []
            
            for sheet_name in wb.sheetnames:
                content.append(f"\n=== 工作表: {sheet_name} ===\n")
                sheet = wb[sheet_name]
                
                for row in sheet.iter_rows(values_only=True):
                    row_data = [str(cell) if cell is not None else "" for cell in row]
                    if any(row_data):
                        content.append(" | ".join(row_data))
            
            wb.close()
            return "\n".join(content)
        except Exception as e:
            return f"解析Excel文档出错: {str(e)}"
    
    @staticmethod
    def parse_powerpoint(file_path):
        try:
            prs = Presentation(file_path)
            content = []
            
            for i, slide in enumerate(prs.slides, 1):
                content.append(f"\n=== 第 {i} 页 ===\n")
                
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        content.append(shape.text)
                    
                    if hasattr(shape, "table"):
                        content.append("\n--- 表格 ---\n")
                        for row in shape.table.rows:
                            row_data = [cell.text for cell in row.cells]
                            content.append(" | ".join(row_data))
                        content.append("\n")
            
            return "\n".join(content)
        except Exception as e:
            return f"解析PowerPoint文档出错: {str(e)}"
    
    @staticmethod
    def parse_txt(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, "r", encoding="gbk") as f:
                    return f.read()
            except Exception as e:
                return f"解析TXT文档出错: {str(e)}"
        except Exception as e:
            return f"解析TXT文档出错: {str(e)}"
    
    @staticmethod
    def parse_markdown(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                md_content = f.read()
            
            html = markdown.markdown(md_content)
            soup = BeautifulSoup(html, "html.parser")
            return soup.get_text()
        except Exception as e:
            return f"解析Markdown文档出错: {str(e)}"
    
    @staticmethod
    def parse_html(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, "html.parser")
            
            for script in soup(["script", "style"]):
                script.decompose()
            
            return soup.get_text(separator="\n", strip=True)
        except Exception as e:
            return f"解析HTML文档出错: {str(e)}"
    
    @staticmethod
    def parse_pdf(file_path):
        try:
            from pdf_parser import PDFParser
            with PDFParser(file_path) as parser:
                result = parser.extract_all()
                return result["text"]
        except Exception as e:
            return f"解析PDF文档出错: {str(e)}"
    
    @staticmethod
    def get_supported_extensions():
        return {
            ".pdf": "PDF文档",
            ".docx": "Word文档",
            ".doc": "Word文档",
            ".xlsx": "Excel文档",
            ".xls": "Excel文档",
            ".pptx": "PowerPoint文档",
            ".ppt": "PowerPoint文档",
            ".txt": "文本文档",
            ".md": "Markdown文档",
            ".markdown": "Markdown文档",
            ".html": "HTML文档",
            ".htm": "HTML文档",
            ".jpg": "图片",
            ".jpeg": "图片",
            ".png": "图片"
        }
    
    @staticmethod
    def parse_file(file_path):
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext in [".pdf"]:
            return DocumentParser.parse_pdf(file_path)
        elif ext in [".docx", ".doc"]:
            return DocumentParser.parse_word(file_path)
        elif ext in [".xlsx", ".xls"]:
            return DocumentParser.parse_excel(file_path)
        elif ext in [".pptx", ".ppt"]:
            return DocumentParser.parse_powerpoint(file_path)
        elif ext in [".txt"]:
            return DocumentParser.parse_txt(file_path)
        elif ext in [".md", ".markdown"]:
            return DocumentParser.parse_markdown(file_path)
        elif ext in [".html", ".htm"]:
            return DocumentParser.parse_html(file_path)
        else:
            return f"不支持的文件格式: {ext}"
