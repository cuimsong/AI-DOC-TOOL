import os
os.environ['GRADIO_ANALYTICS_ENABLED'] = 'False'

import gradio as gr
from config import Config
from file_handler import FileHandler
from pdf_parser import PDFParser
from ocr_engine import OCREngine
from llm_client import LLMClient
from ppt_generator import PPTGenerator
from templates import Templates
from file_converter import FileConverter
from document_parser import DocumentParser
from datetime import datetime

class HistoryManager:
    def __init__(self, max_items=10):
        self.history = []
        self.max_items = max_items
    
    def add(self, item_type, content, filename=""):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        item = {
            "type": item_type,
            "content": content,
            "filename": filename,
            "timestamp": timestamp
        }
        self.history.insert(0, item)
        if len(self.history) > self.max_items:
            self.history = self.history[:self.max_items]
    
    def get_history(self):
        return self.history
    
    def get_history_dropdown(self):
        if not self.history:
            return ["暂无历史记录"]
        return [f"{item['type']} - {item['timestamp']}" for item in self.history]
    
    def get_content_by_index(self, index):
        if 0 <= index < len(self.history):
            return self.history[index]["content"]
        return ""

class AIDocTool:
    def __init__(self):
        Config.ensure_dirs()
        self.llm_client = None
        self.ocr_engine = OCREngine(use_gpu=False)
        self.current_content = ""
        self.current_api_key = ""
        self.history_manager = HistoryManager()
        
        if Config.DEFAULT_API_KEY and Config.DEFAULT_API_KEY.strip():
            self.set_api_key(Config.DEFAULT_API_KEY)
    
    def set_api_key(self, api_key):
        self.current_api_key = api_key
        if api_key and api_key.strip():
            self.llm_client = LLMClient(api_key=api_key, base_url=Config.API_BASE_URL, model=Config.MODEL_NAME)
            return "✅ API Key 配置成功！"
        return "❌ 请输入有效的 API Key"
    
    def process_files(self, files, progress=gr.Progress()):
        if not files:
            return "请先上传文件", self.history_manager.get_history_dropdown()
        
        all_text = ""
        total_files = len(files)
        temp_files_to_cleanup = []
        
        for i, file in enumerate(files):
            progress((i + 1) / total_files, desc=f"处理文件 {i + 1}/{total_files}")
            
            try:
                file_name = file.name if hasattr(file, 'name') else 'unknown'
                
                if hasattr(file, 'path') and os.path.exists(file.path):
                    file_path = file.path
                    need_cleanup = False
                else:
                    file_path = FileHandler.save_uploaded_file(file, Config.TEMP_DIR)
                    temp_files_to_cleanup.append(file_path)
                    need_cleanup = True
                
                is_valid, size_msg = Config.check_file_size(file_path)
                if not is_valid:
                    all_text += f"=== 文件名: {file_name} ===\n{size_msg}\n\n"
                    continue
                
                text = DocumentParser.parse_file(file_path)
                all_text += f"=== 文件名: {file_name} ===\n"
                all_text += text + "\n\n"
                
            except Exception as e:
                file_name = file.name if hasattr(file, 'name') else 'unknown'
                all_text += f"=== 处理文件 {file_name} 时出错: {str(e)} ===\n\n"
            
            if (i + 1) % 2 == 0:
                import gc
                gc.collect()
        
        for temp_file in temp_files_to_cleanup:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except:
                pass
        
        import gc
        gc.collect()
        
        self.current_content = all_text
        self.history_manager.add("文档解析", all_text, f"{len(files)}个文件")
        
        return all_text, self.history_manager.get_history_dropdown()
    
    def generate_summary(self, content, template_name="学术论文", summary_length="详细版", progress=gr.Progress()):
        if not self.llm_client:
            return "请先配置 API Key", self.history_manager.get_history_dropdown()
        
        if not content:
            return "请先上传并解析文档", self.history_manager.get_history_dropdown()
        
        progress(0.5, desc="正在生成摘要...")
        summary = self.llm_client.generate_structured_summary(content, template_name, summary_length)
        
        self.history_manager.add("摘要生成", summary, f"模板:{template_name}")
        return summary, self.history_manager.get_history_dropdown()
    
    def translate_content(self, content, target_lang="中文", mode="学术规范", terminology="", bilingual=False, progress=gr.Progress()):
        if not self.llm_client:
            return "请先配置 API Key", self.history_manager.get_history_dropdown()
        
        if not content:
            return "请先上传并解析文档", self.history_manager.get_history_dropdown()
        
        progress(0.5, desc="正在翻译...")
        translation = self.llm_client.translate(
            content, 
            target_lang=target_lang, 
            mode=mode, 
            terminology=terminology,
            bilingual=bilingual
        )
        
        self.history_manager.add("翻译", translation, f"{target_lang}-{mode}")
        return translation, self.history_manager.get_history_dropdown()
    
    def generate_ppt(self, content, outline_level=3, template_type="学术汇报", notes_text="", progress=gr.Progress()):
        if not self.llm_client:
            return None, "请先配置 API Key", self.history_manager.get_history_dropdown()
        
        if not content:
            return None, "请先上传并解析文档", self.history_manager.get_history_dropdown()
        
        progress(0.3, desc="生成PPT大纲...")
        outline = self.llm_client.generate_ppt_outline(content, outline_level, template_type)
        
        notes_dict = {}
        if notes_text and notes_text.strip():
            note_lines = notes_text.strip().split("\n")
            for i, note in enumerate(note_lines):
                if note.strip():
                    notes_dict[str(i)] = note.strip()
        
        progress(0.7, desc="创建PPT文件...")
        generator = PPTGenerator(template_type=template_type)
        generator.generate_from_outline(outline, notes_dict)
        
        output_path = os.path.join(Config.OUTPUT_DIR, "presentation.pptx")
        generator.save(output_path)
        
        progress(1.0, desc="完成！")
        
        self.history_manager.add("PPT生成", outline, template_type)
        return output_path, outline, self.history_manager.get_history_dropdown()
    
    def load_history(self, history_index):
        if history_index and history_index != "暂无历史记录":
            for i, item in enumerate(self.history_manager.history):
                if f"{item['type']} - {item['timestamp']}" == history_index:
                    return item["content"]
        return ""
    
    def download_txt(self, content):
        if not content:
            return None
        output_path = os.path.join(Config.OUTPUT_DIR, "result.txt")
        FileHandler.save_as_txt(content, output_path)
        return output_path
    
    def download_docx(self, content):
        if not content:
            return None
        output_path = os.path.join(Config.OUTPUT_DIR, "result.docx")
        FileHandler.save_as_docx(content, output_path)
        return output_path
    
    def convert_files(self, files, conversion_type, progress=gr.Progress()):
        if not files:
            return None, "请先上传文件"
        
        temp_files_to_cleanup = []
        input_file_paths = []
        
        try:
            for file in files:
                if hasattr(file, 'path') and os.path.exists(file.path):
                    input_file_paths.append(file.path)
                else:
                    file_path = FileHandler.save_uploaded_file(file, Config.TEMP_DIR)
                    input_file_paths.append(file_path)
                    temp_files_to_cleanup.append(file_path)
            
            if not input_file_paths:
                return None, "没有有效的文件"
            
            output_path = os.path.join(Config.OUTPUT_DIR, f"converted_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            
            if conversion_type == "图片 → PDF":
                output_path += ".pdf"
                success, msg = FileConverter.image_to_pdf(input_file_paths, output_path)
            elif conversion_type == "PDF → 图片":
                success, result = FileConverter.pdf_to_images(input_file_paths[0], Config.OUTPUT_DIR, progress)
                if success:
                    return result, f"转换成功！生成了 {len(result)} 张图片"
                else:
                    return None, result
            elif conversion_type == "PDF → DOCX":
                output_path += ".docx"
                success, msg = FileConverter.pdf_to_docx(input_file_paths[0], output_path, progress)
            elif conversion_type == "DOCX → PDF":
                output_path += ".pdf"
                success, msg = FileConverter.docx_to_pdf(input_file_paths[0], output_path)
            elif conversion_type == "图片 → DOCX":
                output_path += ".docx"
                success, msg = FileConverter.images_to_docx(input_file_paths, output_path)
            else:
                return None, "不支持的转换类型"
            
            for temp_file in temp_files_to_cleanup:
                try:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                except:
                    pass
            
            if success:
                return output_path, msg
            else:
                return None, msg
            
        except Exception as e:
            for temp_file in temp_files_to_cleanup:
                try:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                except:
                    pass
            return None, f"转换失败: {str(e)}"

def create_interface():
    tool = AIDocTool()
    
    theme = gr.themes.Soft(
        primary_hue=gr.themes.colors.indigo,
        secondary_hue=gr.themes.colors.blue,
        neutral_hue=gr.themes.colors.slate,
        font=[gr.themes.GoogleFont("Noto Sans SC"), "system-ui", "sans-serif"],
    ).set(
        body_background_fill="#f1f5f9",
        block_background_fill="#ffffff",
        block_border_width="1px",
        block_border_color="#e2e8f0",
        block_shadow="0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06)",
        button_primary_background_fill="#4f46e5",
        button_primary_background_fill_hover="#4338ca",
        button_secondary_background_fill="#f1f5f9",
        button_secondary_background_fill_hover="#e2e8f0",
        button_large_padding="12px 24px",
        button_small_padding="8px 16px",
    )
    
    with gr.Blocks(title="AI 智能文档助手 - AI Doc Assistant", theme=theme, css="""
        .container { max-width: 1600px; margin: 0 auto; padding: 0; }
        .header-section { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 40px 40px;
            margin-bottom: 30px;
            border-radius: 12px;
            box-shadow: 0 10px 25px -5px rgba(102, 126, 234, 0.4);
        }
        .header-title { 
            color: white !important; 
            font-size: 36px !important; 
            font-weight: 700 !important;
            margin-bottom: 8px !important;
        }
        .header-subtitle { 
            color: rgba(255,255,255,0.9) !important; 
            font-size: 16px !important;
        }
        .tab-title { 
            font-size: 15px !important; 
            font-weight: 600 !important; 
            padding: 12px 20px !important;
        }
        .feature-card {
            background: linear-gradient(145deg, #ffffff, #f8fafc);
            border-radius: 12px;
            padding: 24px;
            margin-bottom: 16px;
            border: 1px solid #e2e8f0;
            transition: all 0.3s ease;
        }
        .feature-card:hover {
            border-color: #667eea;
            box-shadow: 0 8px 20px -4px rgba(102, 126, 234, 0.15);
        }
        .quick-upload-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            color: white !important;
            border: none !important;
            font-size: 16px !important;
            font-weight: 600 !important;
            padding: 16px 32px !important;
            border-radius: 10px !important;
            transition: transform 0.2s, box-shadow 0.2s !important;
        }
        .quick-upload-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px -5px rgba(102, 126, 234, 0.5) !important;
        }
        .action-btn {
            border-radius: 8px !important;
            font-weight: 500 !important;
            transition: all 0.2s ease !important;
        }
        .action-btn:hover {
            transform: translateY(-1px);
        }
        .status-box {
            background: #f0fdf4;
            border: 1px solid #86efac;
            border-radius: 8px;
            padding: 12px 16px;
        }
        .config-card {
            background: #f8fafc;
            border-radius: 10px;
            padding: 20px;
            border: 1px solid #e2e8f0;
        }
    """) as demo:
        with gr.Row(elem_classes="header-section"):
            with gr.Column():
                gr.Markdown("""
                <div class="header-title">🤖 AI 智能文档助手</div>
                <div class="header-subtitle">高效、智能、专业的文档处理工具 · 支持多种格式解析 · AI赋能办公自动化</div>
                """)
        
        with gr.Row():
            with gr.Column(scale=1):
                with gr.Group(elem_classes="config-card"):
                    gr.Markdown("### ⚙️ 系统配置")
                    
                    if Config.DEFAULT_API_KEY:
                        gr.Markdown("""
                        <div style="background: #dcfce7; border: 1px solid #86efac; border-radius: 8px; padding: 12px 16px; margin-bottom: 16px;">
                            <div style="font-weight: 600; color: #166534;">✅ API 配置就绪</div>
                            <div style="font-size: 14px; color: #15803d; margin-top: 4px;">模型: %s</div>
                        </div>
                        """ % Config.MODEL_NAME)
                    else:
                        gr.Markdown("""
                        <div style="background: #fef3c7; border: 1px solid #fcd34d; border-radius: 8px; padding: 12px 16px; margin-bottom: 16px;">
                            <div style="font-weight: 600; color: #92400e;">⚠️ 请配置 API Key</div>
                        </div>
                        """)
                    
                    api_key_input = gr.Textbox(
                        label="API Key",
                        placeholder="请输入您的 API Key",
                        type="password",
                        show_label=True
                    )
                    api_key_status = gr.Textbox(
                        label="状态", 
                        interactive=False, 
                        value="已从 .env 文件加载配置" if Config.DEFAULT_API_KEY else "等待配置...",
                        show_label=True
                    )
                    api_key_btn = gr.Button("保存配置", variant="primary", elem_classes="action-btn")
                    
                    api_key_btn.click(
                        fn=tool.set_api_key,
                        inputs=[api_key_input],
                        outputs=[api_key_status]
                    )
                
                with gr.Group(elem_classes="config-card"):
                    gr.Markdown("### 📚 历史记录")
                    history_dropdown = gr.Dropdown(
                        label="最近处理记录",
                        choices=["暂无历史记录"],
                        value="暂无历史记录"
                    )
                    load_history_btn = gr.Button("📂 加载内容", variant="secondary", elem_classes="action-btn")
            
            with gr.Column(scale=2):
                with gr.Group(elem_classes="feature-card"):
                    gr.Markdown("""
                    ### 📤 快速开始
                    上传文件开始处理 · 支持 10+ 种文档格式
                    """)
                    
                    file_upload = gr.File(
                        label="",
                        file_count="multiple",
                        file_types=[".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".ppt", ".txt", ".md", ".markdown", ".html", ".htm", ".jpg", ".jpeg", ".png"],
                        height=120
                    )
                    process_btn = gr.Button("✨ 开始解析", variant="primary", size="lg", elem_classes="quick-upload-btn")
        
        with gr.Tabs(elem_classes="tab-title"):
            with gr.TabItem("📁 文档解析"):
                with gr.Group(elem_classes="feature-card"):
                    gr.Markdown("""
                    #### 📖 功能说明
                    智能解析多种文档格式 · 自动识别表格和文本 · 支持批量处理
                    """)
                    
                    content_output = gr.Textbox(
                        label="解析结果",
                        lines=18,
                        interactive=True
                    )
                    
                    with gr.Row():
                        copy_content_btn = gr.Button("📋 复制内容", variant="secondary", elem_classes="action-btn")
                        download_content_txt_btn = gr.Button("📄 下载 TXT", variant="secondary", elem_classes="action-btn")
                        download_content_docx_btn = gr.Button("📝 下载 DOCX", variant="secondary", elem_classes="action-btn")
                    
                    content_txt_file = gr.File(label="TXT 文件下载", visible=False)
                    content_docx_file = gr.File(label="DOCX 文件下载", visible=False)
            
            with gr.TabItem("📊 摘要生成"):
                with gr.Group(elem_classes="feature-card"):
                    gr.Markdown("""
                    #### 📖 功能说明
                    AI 智能生成文档摘要 · 学术/办公双模板 · 自定义摘要长度
                    """)
                    
                    with gr.Row():
                        template_select = gr.Dropdown(
                            label="📋 模板类型",
                            choices=Templates.get_template_names(),
                            value="学术论文"
                        )
                        summary_length_select = gr.Radio(
                            label="📏 摘要长度",
                            choices=Templates.get_summary_lengths(),
                            value="详细版",
                            info="简短版约300字，详细版约1000字"
                        )
                    
                    summary_btn = gr.Button("✨ 生成摘要", variant="primary", elem_classes="action-btn")
                    summary_output = gr.Textbox(
                        label="摘要结果",
                        lines=18
                    )
                    
                    with gr.Row():
                        copy_summary_btn = gr.Button("📋 复制摘要", variant="secondary", elem_classes="action-btn")
                        download_summary_txt_btn = gr.Button("📄 下载 TXT", variant="secondary", elem_classes="action-btn")
                        download_summary_docx_btn = gr.Button("📝 下载 DOCX", variant="secondary", elem_classes="action-btn")
                    
                    summary_txt_file = gr.File(label="TXT 文件下载", visible=False)
                    summary_docx_file = gr.File(label="DOCX 文件下载", visible=False)
            
            with gr.TabItem("🌐 批量翻译"):
                with gr.Group(elem_classes="feature-card"):
                    gr.Markdown("""
                    #### 📖 功能说明
                    专业文档翻译 · 双语对照输出 · 自定义术语库 · 学术/办公双模式
                    """)
                    
                    with gr.Row():
                        target_lang = gr.Radio(
                            label="🎯 目标语言",
                            choices=["中文", "英文"],
                            value="中文"
                        )
                        translate_mode = gr.Radio(
                            label="📝 翻译模式",
                            choices=["学术规范", "日常办公"],
                            value="学术规范",
                            info="学术规范符合SCI论文标准"
                        )
                    
                    bilingual_output = gr.Checkbox(
                        label="🌍 双语对照输出",
                        value=False,
                        info="开启后同时显示原文和译文"
                    )
                    
                    terminology_input = gr.Textbox(
                        label="📚 专业术语库（可选）",
                        placeholder="请输入专业术语，每行一个，格式：原文=译文\n例如：\nMachine Learning=机器学习\nDeep Learning=深度学习",
                        lines=4
                    )
                    
                    translate_btn = gr.Button("🚀 开始翻译", variant="primary", elem_classes="action-btn")
                    translation_output = gr.Textbox(
                        label="翻译结果",
                        lines=18
                    )
                    
                    with gr.Row():
                        copy_translation_btn = gr.Button("📋 复制译文", variant="secondary", elem_classes="action-btn")
                        download_translation_txt_btn = gr.Button("📄 下载 TXT", variant="secondary", elem_classes="action-btn")
                        download_translation_docx_btn = gr.Button("📝 下载 DOCX", variant="secondary", elem_classes="action-btn")
                    
                    translation_txt_file = gr.File(label="TXT 文件下载", visible=False)
                    translation_docx_file = gr.File(label="DOCX 文件下载", visible=False)
            
            with gr.TabItem("📽️ PPT 生成"):
                with gr.Group(elem_classes="feature-card"):
                    gr.Markdown("""
                    #### 📖 功能说明
                    一键生成专业PPT · 学术/工作双模板 · 支持1-5级大纲 · 自定义备注
                    """)
                    
                    with gr.Row():
                        ppt_template = gr.Radio(
                            label="🎨 PPT 模板",
                            choices=["学术汇报", "工作汇报", "现代简约", "创意设计", "专业商务"],
                            value="学术汇报",
                            info="选择适合的PPT风格"
                        )
                        outline_level = gr.Slider(
                            label="📐 大纲层级",
                            minimum=1,
                            maximum=5,
                            value=3,
                            step=1
                        )
                    
                    ppt_notes = gr.Textbox(
                        label="📝 每页备注（可选）",
                        placeholder="请输入每页PPT的备注内容，每行一条，按顺序对应\n例如：\n封面页备注：欢迎各位评委老师\n研究背景备注：本领域最新研究进展\n...",
                        lines=4
                    )
                    
                    ppt_btn = gr.Button("🎬 生成 PPT", variant="primary", elem_classes="action-btn")
                    ppt_outline_output = gr.Textbox(
                        label="PPT 大纲预览",
                        lines=10
                    )
                    ppt_file = gr.File(label="PPT 文件下载")
            
            with gr.TabItem("🔄 格式转换"):
                with gr.Group(elem_classes="feature-card"):
                    gr.Markdown("""
                    #### 📖 功能说明
                    多种格式互转 · PDF/Word/图片自由切换 · 批量转换支持
                    """)
                    
                    convert_file_upload = gr.File(
                        label="📤 上传文件",
                        file_count="multiple",
                        file_types=[".pdf", ".jpg", ".jpeg", ".png", ".docx"]
                    )
                    
                    conversion_type_select = gr.Radio(
                        label="🔄 转换类型",
                        choices=FileConverter.get_conversion_options(),
                        value="图片 → PDF"
                    )
                    
                    convert_btn = gr.Button("🔄 开始转换", variant="primary", elem_classes="action-btn")
                    convert_status = gr.Textbox(label="转换状态", interactive=False)
                    convert_file_output = gr.File(label="转换结果下载", file_count="multiple")
        
        process_btn.click(
            fn=tool.process_files,
            inputs=[file_upload],
            outputs=[content_output, history_dropdown]
        )
        
        load_history_btn.click(
            fn=tool.load_history,
            inputs=[history_dropdown],
            outputs=[content_output]
        )
        
        summary_btn.click(
            fn=tool.generate_summary,
            inputs=[content_output, template_select, summary_length_select],
            outputs=[summary_output, history_dropdown]
        )
        
        translate_btn.click(
            fn=tool.translate_content,
            inputs=[content_output, target_lang, translate_mode, terminology_input, bilingual_output],
            outputs=[translation_output, history_dropdown]
        )
        
        ppt_btn.click(
            fn=tool.generate_ppt,
            inputs=[content_output, outline_level, ppt_template, ppt_notes],
            outputs=[ppt_file, ppt_outline_output, history_dropdown]
        )
        
        copy_content_btn.click(
            fn=lambda x: x,
            inputs=[content_output],
            outputs=None
        )
        
        copy_summary_btn.click(
            fn=lambda x: x,
            inputs=[summary_output],
            outputs=None
        )
        
        copy_translation_btn.click(
            fn=lambda x: x,
            inputs=[translation_output],
            outputs=None
        )
        
        download_content_txt_btn.click(
            fn=tool.download_txt,
            inputs=[content_output],
            outputs=[content_txt_file]
        ).then(
            fn=lambda x: gr.update(visible=True, value=x),
            inputs=[content_txt_file],
            outputs=[content_txt_file]
        )
        
        download_content_docx_btn.click(
            fn=tool.download_docx,
            inputs=[content_output],
            outputs=[content_docx_file]
        ).then(
            fn=lambda x: gr.update(visible=True, value=x),
            inputs=[content_docx_file],
            outputs=[content_docx_file]
        )
        
        download_summary_txt_btn.click(
            fn=tool.download_txt,
            inputs=[summary_output],
            outputs=[summary_txt_file]
        ).then(
            fn=lambda x: gr.update(visible=True, value=x),
            inputs=[summary_txt_file],
            outputs=[summary_txt_file]
        )
        
        download_summary_docx_btn.click(
            fn=tool.download_docx,
            inputs=[summary_output],
            outputs=[summary_docx_file]
        ).then(
            fn=lambda x: gr.update(visible=True, value=x),
            inputs=[summary_docx_file],
            outputs=[summary_docx_file]
        )
        
        download_translation_txt_btn.click(
            fn=tool.download_txt,
            inputs=[translation_output],
            outputs=[translation_txt_file]
        ).then(
            fn=lambda x: gr.update(visible=True, value=x),
            inputs=[translation_txt_file],
            outputs=[translation_txt_file]
        )
        
        download_translation_docx_btn.click(
            fn=tool.download_docx,
            inputs=[translation_output],
            outputs=[translation_docx_file]
        ).then(
            fn=lambda x: gr.update(visible=True, value=x),
            inputs=[translation_docx_file],
            outputs=[translation_docx_file]
        )
        
        convert_btn.click(
            fn=tool.convert_files,
            inputs=[convert_file_upload, conversion_type_select],
            outputs=[convert_file_output, convert_status]
        )
    
    return demo

if __name__ == "__main__":
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0", 
        server_port=7864, 
        share=False
    )
