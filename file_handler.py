import os
import shutil
from docx import Document
from docx.shared import Pt

class FileHandler:
    @staticmethod
    def save_uploaded_file(file_obj, save_dir):
        os.makedirs(save_dir, exist_ok=True)
        
        if hasattr(file_obj, 'name'):
            filename = file_obj.name
        elif hasattr(file_obj, 'orig_name'):
            filename = file_obj.orig_name
        else:
            import uuid
            filename = str(uuid.uuid4()) + ".pdf"
        
        file_path = os.path.join(save_dir, filename)
        
        if hasattr(file_obj, 'path') and os.path.exists(file_obj.path):
            if os.path.abspath(file_obj.path) != os.path.abspath(file_path):
                shutil.copy2(file_obj.path, file_path)
            else:
                return file_path
        elif hasattr(file_obj, 'read'):
            with open(file_path, "wb") as f:
                f.write(file_obj.read())
        elif hasattr(file_obj, 'value'):
            with open(file_path, "wb") as f:
                f.write(file_obj.value)
        elif isinstance(file_obj, str) and os.path.exists(file_obj):
            if os.path.abspath(file_obj) != os.path.abspath(file_path):
                shutil.copy2(file_obj, file_path)
            else:
                return file_path
        else:
            try:
                with open(file_path, "wb") as f:
                    f.write(bytes(file_obj))
            except:
                raise ValueError("无法保存文件: 不支持的文件对象类型")
        
        return file_path
    
    @staticmethod
    def get_supported_extensions():
        from document_parser import DocumentParser
        return DocumentParser.get_supported_extensions()
    
    @staticmethod
    def is_supported_file(filename):
        ext = os.path.splitext(filename)[1].lower()
        from document_parser import DocumentParser
        supported_exts = list(DocumentParser.get_supported_extensions().keys())
        return ext in supported_exts
    
    @staticmethod
    def is_pdf(filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in [".pdf"]
    
    @staticmethod
    def is_image(filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in [".jpg", ".jpeg", ".png"]
    
    @staticmethod
    def is_word(filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in [".docx", ".doc"]
    
    @staticmethod
    def is_excel(filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in [".xlsx", ".xls"]
    
    @staticmethod
    def is_powerpoint(filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in [".pptx", ".ppt"]
    
    @staticmethod
    def is_text(filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in [".txt", ".md", ".markdown", ".html", ".htm"]
    
    @staticmethod
    def save_as_txt(content, output_path):
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        return output_path
    
    @staticmethod
    def save_as_docx(content, output_path):
        doc = Document()
        for paragraph in content.split("\n"):
            if paragraph.strip():
                p = doc.add_paragraph(paragraph)
                p.runs[0].font.size = Pt(12)
        doc.save(output_path)
        return output_path
    
    @staticmethod
    def cleanup_dir(directory):
        if os.path.exists(directory):
            shutil.rmtree(directory)
            os.makedirs(directory, exist_ok=True)
