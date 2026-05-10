import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DEFAULT_API_KEY = os.getenv("API_KEY", "")
    API_BASE_URL = os.getenv("API_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
    MODEL_NAME = os.getenv("MODEL_NAME", "ep-20241227171246-8w9k6")
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4000"))
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
    
    SUPPORTED_PDF_EXT = [".pdf"]
    SUPPORTED_IMAGE_EXT = [".jpg", ".jpeg", ".png"]
    
    TEMP_DIR = "temp"
    OUTPUT_DIR = "output"
    
    MAX_FILE_SIZE_MB = 50
    MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
    
    OCR_LANG = "ch"
    OCR_USE_ANGLE_CLS = True
    OCR_DET_DB_THRESH = 0.3
    OCR_DET_DB_UNCLIP_RATIO = 2.0
    OCR_REC_BATCH_NUM = 6
    OCR_USE_DILATION = True
    OCR_USE_POLYGON = False
    
    @classmethod
    def ensure_dirs(cls):
        os.makedirs(cls.TEMP_DIR, exist_ok=True)
        os.makedirs(cls.OUTPUT_DIR, exist_ok=True)
    
    @classmethod
    def check_file_size(cls, file_path):
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            if size > cls.MAX_FILE_SIZE_BYTES:
                return False, f"文件大小超过{cls.MAX_FILE_SIZE_MB}MB限制"
            return True, ""
        return False, "文件不存在"
