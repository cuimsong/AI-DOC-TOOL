import fitz
import io
from PIL import Image
import sys
import gc

class PDFParser:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path
        self.doc = fitz.open(pdf_path)
        self._page_cache = {}
        
    def extract_text(self):
        text = ""
        for page_num, page in enumerate(self.doc):
            try:
                text += f"\n--- 第 {page_num + 1} 页 ---\n"
                text += page.get_text("text")
            except Exception as e:
                text += f"\n[第 {page_num + 1} 页解析错误: {str(e)}]\n"
            if (page_num + 1) % 10 == 0:
                gc.collect()
        return text
    
    def extract_tables(self):
        tables = []
        for page_num, page in enumerate(self.doc):
            try:
                tabs = page.find_tables()
                for tab_idx, tab in enumerate(tabs):
                    try:
                        table_data = tab.extract()
                        table_info = {
                            "page": page_num + 1,
                            "table_index": tab_idx + 1,
                            "data": table_data,
                            "bbox": tab.bbox,
                            "rows": tab.row_count,
                            "cols": tab.col_count
                        }
                        
                        try:
                            if hasattr(tab, 'to_markdown'):
                                table_info["markdown"] = tab.to_markdown()
                        except:
                            pass
                        
                        tables.append(table_info)
                    except Exception as e:
                        print(f"表格解析警告 (页{page_num + 1},表{tab_idx + 1}): {e}")
                        continue
            except Exception as e:
                print(f"页面表格解析警告 (页{page_num + 1}): {e}")
            if (page_num + 1) % 10 == 0:
                gc.collect()
        return tables
    
    def extract_formulas(self):
        formulas = []
        for page_num, page in enumerate(self.doc):
            try:
                drawings = page.get_drawings()
                for drawing in drawings:
                    if drawing.get('type') in ['f', 's']:
                        bbox = drawing.get('rect', [])
                        if len(bbox) == 4:
                            formulas.append({
                                "page": page_num + 1,
                                "bbox": bbox,
                                "type": "potential_formula"
                            })
            except Exception as e:
                print(f"公式提取警告 (页{page_num + 1}): {e}")
        return formulas
    
    def extract_images(self):
        images = []
        for page_num, page in enumerate(self.doc):
            try:
                image_list = page.get_images()
                for img_idx, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        base_image = self.doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        image_ext = base_image["ext"]
                        
                        with Image.open(io.BytesIO(image_bytes)) as img_obj:
                            width, height = img_obj.size
                            if width < 50 or height < 50:
                                continue
                        
                        images.append({
                            "page": page_num + 1,
                            "index": img_idx + 1,
                            "data": image_bytes,
                            "ext": image_ext
                        })
                    except Exception as e:
                        print(f"图片提取警告 (页{page_num + 1},图{img_idx + 1}): {e}")
                        continue
            except Exception as e:
                print(f"页面图片解析警告 (页{page_num + 1}): {e}")
            if (page_num + 1) % 10 == 0:
                gc.collect()
        return images
    
    def format_table_markdown(self, table_data):
        if not table_data or not table_data.get('data'):
            return ""
        
        rows = table_data['data']
        if not rows:
            return ""
        
        markdown = ""
        for row_idx, row in enumerate(rows):
            clean_row = [str(cell).strip() if cell is not None else "" for cell in row]
            markdown += "| " + " | ".join(clean_row) + " |\n"
            
            if row_idx == 0:
                separator = "| " + " | ".join(["---" for _ in row]) + " |\n"
                markdown += separator
        
        return markdown
    
    def extract_all(self):
        text = self.extract_text()
        tables = self.extract_tables()
        formulas = self.extract_formulas()
        images = self.extract_images()
        
        tables_text = ""
        for table in tables:
            tables_text += f"\n--- 第{table['page']}页 表格{table['table_index']} ---\n"
            if 'markdown' in table:
                tables_text += table['markdown'] + "\n"
            else:
                tables_text += self.format_table_markdown(table) + "\n"
        
        if formulas:
            tables_text += f"\n--- 检测到 {len(formulas)} 个潜在公式区域 ---\n"
        
        full_text = text + tables_text
        
        return {
            "text": full_text,
            "tables": tables,
            "formulas": formulas,
            "images": images
        }
    
    def close(self):
        self._page_cache.clear()
        if self.doc:
            self.doc.close()
        gc.collect()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
