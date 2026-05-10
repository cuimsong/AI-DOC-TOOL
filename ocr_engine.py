import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import gc
from config import Config

class OCREngine:
    def __init__(self, use_gpu=False):
        self.use_gpu = use_gpu
        self.ocr = None
        self._initialize_ocr()
    
    def _initialize_ocr(self):
        try:
            from paddleocr import PaddleOCR
            self.ocr = PaddleOCR(
                use_angle_cls=Config.OCR_USE_ANGLE_CLS,
                lang=Config.OCR_LANG,
                use_gpu=self.use_gpu,
                show_log=False,
                det_db_thresh=Config.OCR_DET_DB_THRESH,
                det_db_unclip_ratio=Config.OCR_DET_DB_UNCLIP_RATIO,
                rec_batch_num=Config.OCR_REC_BATCH_NUM,
                use_dilation=Config.OCR_USE_DILATION,
                use_polygon=Config.OCR_USE_POLYGON
            )
        except Exception as e:
            print(f"OCR初始化失败: {e}")
            self.ocr = None
    
    def preprocess_image(self, image):
        try:
            if isinstance(image, str):
                img = Image.open(image).convert('RGB')
            elif isinstance(image, np.ndarray):
                img = Image.fromarray(image).convert('RGB')
            elif hasattr(image, 'convert'):
                img = image.convert('RGB')
            else:
                return image
            
            original_size = img.size
            max_size = 4000
            if max(original_size) > max_size:
                ratio = max_size / max(original_size)
                new_size = (int(original_size[0] * ratio), int(original_size[1] * ratio))
                img = img.resize(new_size, Image.Resampling.LANCZOS)
            
            img = ImageEnhance.Contrast(img).enhance(1.5)
            img = ImageEnhance.Sharpness(img).enhance(1.3)
            
            img_array = np.array(img)
            return img_array
        except Exception as e:
            print(f"图像预处理警告: {e}")
            return image
    
    def recognize_text(self, image_path):
        if self.ocr is None:
            return "OCR引擎未初始化"
        
        try:
            result = self.ocr.ocr(image_path, cls=True)
            text_lines = []
            
            if result and result[0]:
                sorted_lines = sorted(result[0], key=lambda x: (x[0][0][1], x[0][0][0]))
                
                for line in sorted_lines:
                    if line and len(line) >= 2:
                        text_info = line[1]
                        if isinstance(text_info, tuple) and len(text_info) >= 2:
                            text = text_info[0]
                            confidence = text_info[1]
                            if confidence > 0.5:
                                text_lines.append(text)
            
            result_text = "\n".join(text_lines)
            gc.collect()
            return result_text
        except Exception as e:
            print(f"OCR识别错误: {e}")
            gc.collect()
            return f"OCR识别失败: {str(e)}"
    
    def recognize_with_preprocess(self, image_path):
        if self.ocr is None:
            return "OCR引擎未初始化"
        
        try:
            processed_img = self.preprocess_image(image_path)
            
            result = self.ocr.ocr(processed_img, cls=True)
            text_lines = []
            
            if result and result[0]:
                sorted_lines = sorted(result[0], key=lambda x: (x[0][0][1], x[0][0][0]))
                
                for line in sorted_lines:
                    if line and len(line) >= 2:
                        text_info = line[1]
                        if isinstance(text_info, tuple) and len(text_info) >= 2:
                            text = text_info[0]
                            confidence = text_info[1]
                            if confidence > 0.5:
                                text_lines.append(text)
            
            result_text = "\n".join(text_lines)
            gc.collect()
            return result_text
        except Exception as e:
            print(f"OCR预处理识别错误: {e}")
            gc.collect()
            return self.recognize_text(image_path)
    
    def recognize_table(self, image_path):
        return self.recognize_with_preprocess(image_path)
    
    def recognize_formula(self, image_path):
        try:
            from PIL import Image
            import base64
            import io
            
            text_result = self.recognize_with_preprocess(image_path)
            
            formula_hint = ""
            if any(keyword in text_result for keyword in ['∑', '∫', '√', 'π', '∞', '±', '≠', '≤', '≥', '×', '÷', '^', '_']):
                formula_hint = "\n[提示: 检测到可能包含数学公式]\n"
            
            gc.collect()
            return text_result + formula_hint
        except Exception as e:
            print(f"公式识别警告: {e}")
            gc.collect()
            return self.recognize_with_preprocess(image_path)
