import os
from PIL import Image
import fitz
from docx import Document
from docx.shared import Inches
from io import BytesIO

try:
    import pythoncom
    from win32com.client import Dispatch
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False

class FileConverter:
    @staticmethod
    def image_to_pdf(image_paths, output_path):
        if not image_paths:
            return False, "请提供图片文件"
        
        try:
            images = []
            for img_path in image_paths:
                img = Image.open(img_path)
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                images.append(img)
            
            if images:
                images[0].save(
                    output_path,
                    save_all=True,
                    append_images=images[1:],
                    format='PDF'
                )
                return True, f"转换成功！保存至: {output_path}"
            return False, "没有有效的图片"
        except Exception as e:
            return False, f"转换失败: {str(e)}"
    
    @staticmethod
    def pdf_to_images(pdf_path, output_dir, progress_callback=None):
        try:
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            image_paths = []
            
            for page_num in range(total_pages):
                if progress_callback:
                    progress_callback((page_num + 1) / total_pages, desc=f"转换第 {page_num + 1}/{total_pages} 页")
                
                page = doc[page_num]
                pix = page.get_pixmap()
                img_path = os.path.join(output_dir, f"page_{page_num + 1}.png")
                pix.save(img_path)
                image_paths.append(img_path)
            
            doc.close()
            return True, image_paths
        except Exception as e:
            return False, f"转换失败: {str(e)}"
    
    @staticmethod
    def pdf_to_docx(pdf_path, output_path, progress_callback=None):
        try:
            doc = fitz.open(pdf_path)
            docx_doc = Document()
            total_pages = len(doc)
            
            for page_num in range(total_pages):
                if progress_callback:
                    progress_callback((page_num + 1) / total_pages, desc=f"转换第 {page_num + 1}/{total_pages} 页")
                
                page = doc[page_num]
                text = page.get_text()
                
                if text.strip():
                    docx_doc.add_paragraph(text)
                    docx_doc.add_paragraph()
                
                images = page.get_images(full=True)
                for img_idx, img in enumerate(images):
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_stream = BytesIO(image_bytes)
                    docx_doc.add_picture(image_stream, width=Inches(6))
                    docx_doc.add_paragraph()
            
            doc.close()
            docx_doc.save(output_path)
            return True, f"转换成功！保存至: {output_path}"
        except Exception as e:
            return False, f"转换失败: {str(e)}"
    
    @staticmethod
    def docx_to_pdf(docx_path, output_path):
        if not HAS_WIN32:
            return False, "缺少 pywin32 依赖，DOCX→PDF 转换不可用"
        
        try:
            pythoncom.CoInitialize()
            word = Dispatch("Word.Application")
            word.Visible = False
            word.DisplayAlerts = 0
            
            doc = word.Documents.Open(os.path.abspath(docx_path))
            doc.SaveAs(os.path.abspath(output_path), FileFormat=17)
            doc.Close()
            word.Quit()
            
            return True, f"转换成功！保存至: {output_path}"
        except Exception as e:
            return False, f"转换失败: {str(e)}"
        finally:
            try:
                pythoncom.CoUninitialize()
            except:
                pass
    
    @staticmethod
    def images_to_docx(image_paths, output_path):
        try:
            doc = Document()
            
            for img_path in image_paths:
                doc.add_picture(img_path, width=Inches(6))
                doc.add_paragraph()
            
            doc.save(output_path)
            return True, f"转换成功！保存至: {output_path}"
        except Exception as e:
            return False, f"转换失败: {str(e)}"
    
    @staticmethod
    def get_conversion_options():
        options = [
            "图片 → PDF",
            "PDF → 图片",
            "PDF → DOCX",
            "图片 → DOCX"
        ]
        if HAS_WIN32:
            options.append("DOCX → PDF")
        return options
