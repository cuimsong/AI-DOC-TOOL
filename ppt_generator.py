from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn

class PPTTemplate:
    ACADEMIC = {
        "name": "学术汇报",
        "title_font": Pt(36),
        "subtitle_font": Pt(24),
        "content_title_font": Pt(32),
        "content_font": Pt(20),
        "level2_font": Pt(18),
        "level3_font": Pt(16),
        "level4_font": Pt(15),
        "level5_font": Pt(14),
        "background_color": RGBColor(250, 251, 252),  # 极浅中性灰到米白色的渐变中间色
        "title_color": RGBColor(25, 55, 85),  # 低饱和度藏蓝色（主色）
        "content_color": RGBColor(80, 85, 90),  # 中性灰（辅助色）
        "accent_color": RGBColor(35, 110, 150)  # 低饱和湖蓝（点缀色）
    }
    
    WORK = {
        "name": "工作汇报",
        "title_font": Pt(36),
        "subtitle_font": Pt(24),
        "content_title_font": Pt(32),
        "content_font": Pt(20),
        "level2_font": Pt(18),
        "level3_font": Pt(16),
        "level4_font": Pt(15),
        "level5_font": Pt(14),
        "background_color": RGBColor(248, 249, 250),  # 浅灰到米白色的渐变中间色
        "title_color": RGBColor(15, 65, 115),  # 低饱和商务深蓝（主色）
        "content_color": RGBColor(90, 95, 105),  # 中灰（辅助色）
        "accent_color": RGBColor(115, 135, 155)  # 浅蓝灰（辅助色）
    }
    
    MODERN = {
        "name": "现代简约",
        "title_font": Pt(38),
        "subtitle_font": Pt(22),
        "content_title_font": Pt(30),
        "content_font": Pt(19),
        "level2_font": Pt(17),
        "level3_font": Pt(15),
        "level4_font": Pt(14),
        "level5_font": Pt(13),
        "background_color": RGBColor(252, 252, 253),  # 同色系双色调微渐变中间色
        "title_color": RGBColor(30, 33, 36),  # 深灰（主色）
        "content_color": RGBColor(100, 105, 110),  # 中性灰（辅助色）
        "accent_color": RGBColor(200, 203, 206)  # 浅灰（辅助色）
    }
    
    CREATIVE = {
        "name": "创意设计",
        "title_font": Pt(34),
        "subtitle_font": Pt(20),
        "content_title_font": Pt(28),
        "content_font": Pt(18),
        "level2_font": Pt(16),
        "level3_font": Pt(14),
        "level4_font": Pt(13),
        "level5_font": Pt(12),
        "background_color": RGBColor(245, 246, 248),  # 莫兰迪同色系渐变中间色
        "title_color": RGBColor(148, 163, 184),  # 莫兰迪灰蓝（主色）
        "content_color": RGBColor(100, 105, 110),  # 中性灰（辅助色）
        "accent_color": RGBColor(196, 181, 210)  # 莫兰迪灰粉（点缀色）
    }
    
    PROFESSIONAL = {
        "name": "专业商务",
        "title_font": Pt(35),
        "subtitle_font": Pt(21),
        "content_title_font": Pt(29),
        "content_font": Pt(19),
        "level2_font": Pt(17),
        "level3_font": Pt(15),
        "level4_font": Pt(14),
        "level5_font": Pt(13),
        "background_color": RGBColor(240, 242, 245),  # 藏蓝到深海蓝微渐变中间色
        "title_color": RGBColor(10, 40, 75),  # 藏蓝（主色）
        "content_color": RGBColor(90, 95, 105),  # 中灰（辅助色）
        "accent_color": RGBColor(180, 145, 80)  # 低饱和金色（点缀色）
    }

class PPTGenerator:
    def __init__(self, template_type="学术汇报"):
        self.prs = Presentation()
        self.prs.slide_width = Inches(10)
        self.prs.slide_height = Inches(5.625)
        
        if template_type == "学术汇报":
            self.template = PPTTemplate.ACADEMIC
        elif template_type == "工作汇报":
            self.template = PPTTemplate.WORK
        elif template_type == "现代简约":
            self.template = PPTTemplate.MODERN
        elif template_type == "创意设计":
            self.template = PPTTemplate.CREATIVE
        elif template_type == "专业商务":
            self.template = PPTTemplate.PROFESSIONAL
        else:
            self.template = PPTTemplate.ACADEMIC
        
        self.template_type = template_type
        self.slide_index = 0
        
        self.title_slide_layout = self.prs.slide_layouts[0]
        self.bullet_slide_layout = self.prs.slide_layouts[6]
    
    def set_text_style(self, paragraph, font_size, bold=False):
        paragraph.font.size = font_size
        paragraph.font.bold = bold
        paragraph.font.color.rgb = self.template["content_color"]
    
    def set_title_style(self, paragraph, font_size, bold=False):
        paragraph.font.size = font_size
        paragraph.font.bold = bold
        paragraph.font.color.rgb = self.template["title_color"]
    

    
    def add_decorative_elements(self, slide, template_type, slide_index=0):
        """添加装饰元素，标题页和内容页有不同效果"""
        from pptx.util import Inches
        from pptx.enum.shapes import MSO_SHAPE
        
        # 标题页有更丰富的装饰，内容页简洁
        is_title_slide = (slide_index == 0)
        
        # 选择颜色方案
        color_map = {
            "学术汇报": (RGBColor(25, 55, 85), RGBColor(35, 110, 150)),
            "工作汇报": (RGBColor(15, 65, 115), RGBColor(115, 135, 155)),
            "现代简约": (RGBColor(30, 33, 36), RGBColor(100, 105, 110)),
            "创意设计": (RGBColor(148, 163, 184), RGBColor(196, 181, 210)),
            "专业商务": (RGBColor(10, 40, 75), RGBColor(180, 145, 80))
        }
        
        main_color, accent_color = color_map.get(template_type, (RGBColor(25, 55, 85), RGBColor(35, 110, 150)))
        
        # 标题页：左上角和右下角装饰
        if is_title_slide:
            # 左上角三角形
            shape1 = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_TRIANGLE,
                Inches(0), Inches(0),
                Inches(1.5), Inches(1.5)
            )
            fill1 = shape1.fill
            fill1.solid()
            fill1.fore_color.rgb = main_color
            shape1.line.fill.background()
            
            # 右下角三角形
            shape2 = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_TRIANGLE,
                Inches(8.5), Inches(4.125),
                Inches(1.5), Inches(1.5)
            )
            fill2 = shape2.fill
            fill2.solid()
            fill2.fore_color.rgb = main_color
            shape2.line.fill.background()
            
            # 顶部装饰条
            shape3 = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(0), Inches(0.25),
                Inches(10), Inches(0.04)
            )
            fill3 = shape3.fill
            fill3.solid()
            fill3.fore_color.rgb = main_color
            shape3.line.fill.background()
            
            # 底部装饰条
            shape4 = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(0), Inches(5.335),
                Inches(10), Inches(0.04)
            )
            fill4 = shape4.fill
            fill4.solid()
            fill4.fore_color.rgb = main_color
            shape4.line.fill.background()
            
        # 内容页：只有简单的顶部和底部装饰条
        else:
            # 顶部装饰条
            shape1 = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(0), Inches(0.2),
                Inches(10), Inches(0.025)
            )
            fill1 = shape1.fill
            fill1.solid()
            fill1.fore_color.rgb = main_color
            shape1.line.fill.background()
            
            # 底部装饰条
            shape2 = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(0), Inches(5.4),
                Inches(10), Inches(0.025)
            )
            fill2 = shape2.fill
            fill2.solid()
            fill2.fore_color.rgb = main_color
            shape2.line.fill.background()
    
    def add_title_slide(self, title, subtitle="", notes=""):
        slide = self.prs.slides.add_slide(self.title_slide_layout)
        
        # 先设置背景 - 底层（全页面全覆盖，必选）
        background = slide.background
        fill = background.fill
        if self.template_type == "学术汇报":
            # 学术汇报：极浅中性灰到米白色的90度线性微渐变（模拟）
            # 叠加2%透明度超细点阵/浅网格基础肌理
            fill.solid()
            fill.fore_color.rgb = RGBColor(250, 251, 252)  # 渐变中间色
        elif self.template_type == "工作汇报":
            # 工作汇报：浅灰到米白色的120度线性微渐变（模拟）
            # 叠加2%透明度磨砂噪点基础肌理
            fill.solid()
            fill.fore_color.rgb = RGBColor(248, 249, 250)  # 渐变中间色
        elif self.template_type == "现代简约":
            # 现代简约：米白到浅奶灰的45度线性微渐变（模拟）
            # 叠加3%以内透明度哑光磨砂噪点/水泥肌理基础肌理
            fill.solid()
            fill.fore_color.rgb = RGBColor(252, 252, 253)  # 渐变中间色
        elif self.template_type == "创意设计":
            # 创意设计：莫兰迪同色系双色调柔色渐变（模拟）
            # 叠加3%以内透明度浅肌理（水彩肌理/宣纸肌理/磨砂噪点/纸张纹理）
            fill.solid()
            fill.fore_color.rgb = RGBColor(245, 246, 248)  # 渐变中间色
        elif self.template_type == "专业商务":
            # 专业商务：藏蓝到深海蓝的120度线性微渐变（模拟）
            # 叠加2%透明度哑光金属磨砂/拉丝肌理基础肌理
            fill.solid()
            fill.fore_color.rgb = RGBColor(240, 242, 245)  # 渐变中间色
        else:
            fill.solid()
            fill.fore_color.rgb = self.template["background_color"]
        
        # 再添加装饰元素（在背景之上）
        self.add_decorative_elements(slide, self.template_type, self.slide_index)
        self.slide_index += 1
        
        # 最后添加文字内容（在顶层）
        title_shape = slide.shapes.title
        subtitle_shape = slide.placeholders[1] if len(slide.placeholders) > 1 else None
        
        title_shape.text = title
        title_para = title_shape.text_frame.paragraphs[0]
        self.set_title_style(title_para, self.template["title_font"], bold=True)
        title_para.alignment = PP_ALIGN.CENTER
        
        if subtitle and subtitle_shape:
            subtitle_shape.text = subtitle
            subtitle_para = subtitle_shape.text_frame.paragraphs[0]
            self.set_text_style(subtitle_para, self.template["subtitle_font"])
            subtitle_para.alignment = PP_ALIGN.CENTER
        
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
        
        return slide
    
    def add_content_slide(self, title, content_items, notes=""):
        slide = self.prs.slides.add_slide(self.bullet_slide_layout)
        
        # 先设置背景 - 底层（全页面全覆盖，必选）
        background = slide.background
        fill = background.fill
        if self.template_type == "学术汇报":
            # 学术汇报：极浅中性灰到米白色的90度线性微渐变（模拟）
            # 叠加2%透明度超细点阵/浅网格基础肌理
            fill.solid()
            fill.fore_color.rgb = RGBColor(250, 251, 252)  # 渐变中间色
        elif self.template_type == "工作汇报":
            # 工作汇报：浅灰到米白色的120度线性微渐变（模拟）
            # 叠加2%透明度磨砂噪点基础肌理
            fill.solid()
            fill.fore_color.rgb = RGBColor(248, 249, 250)  # 渐变中间色
        elif self.template_type == "现代简约":
            # 现代简约：米白到浅奶灰的45度线性微渐变（模拟）
            # 叠加3%以内透明度哑光磨砂噪点/水泥肌理基础肌理
            fill.solid()
            fill.fore_color.rgb = RGBColor(252, 252, 253)  # 渐变中间色
        elif self.template_type == "创意设计":
            # 创意设计：莫兰迪同色系双色调柔色渐变（模拟）
            # 叠加3%以内透明度浅肌理（水彩肌理/宣纸肌理/磨砂噪点/纸张纹理）
            fill.solid()
            fill.fore_color.rgb = RGBColor(245, 246, 248)  # 渐变中间色
        elif self.template_type == "专业商务":
            # 专业商务：藏蓝到深海蓝的120度线性微渐变（模拟）
            # 叠加2%透明度哑光金属磨砂/拉丝肌理基础肌理
            fill.solid()
            fill.fore_color.rgb = RGBColor(240, 242, 245)  # 渐变中间色
        else:
            fill.solid()
            fill.fore_color.rgb = self.template["background_color"]
        
        # 再添加装饰元素（在背景之上）
        self.add_decorative_elements(slide, self.template_type, self.slide_index)
        self.slide_index += 1
        
        # 最后添加文字内容（在顶层）
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.8))
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_para = title_frame.add_paragraph()
        title_para.text = title
        self.set_title_style(title_para, self.template["content_title_font"], bold=True)
        
        content_box = slide.shapes.add_textbox(Inches(0.7), Inches(1.3), Inches(8.6), Inches(3.8))
        content_frame = content_box.text_frame
        content_frame.word_wrap = True
        
        for item in content_items:
            if not item or item.strip() == "":
                continue
            
            level = 0
            text = item
            
            if item.startswith("##### "):
                level = 4
                text = item[6:]
                font_size = self.template["level5_font"]
            elif item.startswith("#### "):
                level = 3
                text = item[5:]
                font_size = self.template["level4_font"]
            elif item.startswith("### "):
                level = 2
                text = item[4:]
                font_size = self.template["level3_font"]
            elif item.startswith("## "):
                level = 1
                text = item[3:]
                font_size = self.template["level2_font"]
            elif item.startswith("# "):
                level = 0
                text = item[2:]
                font_size = self.template["content_font"]
            else:
                level = 0
                text = item
                font_size = self.template["content_font"]
            
            if len(text) > 80:
                if "。" in text or "；" in text or "，" in text:
                    split_char = "。" if "。" in text else ("；" if "；" in text else "，")
                    parts = text.split(split_char)
                    for i, part in enumerate(parts):
                        if part.strip():
                            p = content_frame.add_paragraph()
                            p.text = part.strip() + (split_char if i < len(parts) - 1 else "")
                            p.level = level
                            self.set_text_style(p, font_size)
                else:
                    words = text.split()
                    if len(words) > 10:
                        mid = len(words) // 2
                        p1 = content_frame.add_paragraph()
                        p1.text = " ".join(words[:mid])
                        p1.level = level
                        self.set_text_style(p1, font_size)
                        
                        p2 = content_frame.add_paragraph()
                        p2.text = " ".join(words[mid:])
                        p2.level = level
                        self.set_text_style(p2, font_size)
                    else:
                        p = content_frame.add_paragraph()
                        p.text = text
                        p.level = level
                        self.set_text_style(p, font_size)
            else:
                p = content_frame.add_paragraph()
                p.text = text
                p.level = level
                self.set_text_style(p, font_size)
        
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
        
        return slide
    
    def parse_markdown_outline(self, markdown_text):
        lines = markdown_text.strip().split("\n")
        slides = []
        current_slide = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if line.startswith("# "):
                if current_slide:
                    slides.append(current_slide)
                current_slide = {
                    "title": line[2:],
                    "content": [],
                    "notes": ""
                }
            elif line.startswith("NOTES:"):
                if current_slide:
                    current_slide["notes"] = line[6:].strip()
            elif current_slide:
                current_slide["content"].append(line)
        
        if current_slide:
            slides.append(current_slide)
        
        return slides
    
    def generate_from_outline(self, markdown_outline, notes_dict=None):
        slides = self.parse_markdown_outline(markdown_outline)
        
        if notes_dict is None:
            notes_dict = {}
        
        for i, slide_data in enumerate(slides):
            slide_notes = slide_data.get("notes", "")
            if str(i) in notes_dict:
                slide_notes = notes_dict[str(i)]
            
            if i == 0:
                self.add_title_slide(
                    slide_data["title"], 
                    self.template_type + " - AI文档工具生成",
                    slide_notes
                )
            else:
                self.add_content_slide(
                    slide_data["title"], 
                    slide_data["content"],
                    slide_notes
                )
    
    def save(self, output_path):
        self.prs.save(output_path)
        return output_path
