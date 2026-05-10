class Templates:
    ACADEMIC_PAPER = {
        "name": "学术论文",
        "sections": [
            "研究背景",
            "核心创新点",
            "研究方法",
            "实验结果",
            "研究结论",
            "关键词"
        ],
        "prompt": """请根据以下文档内容生成学术论文摘要，使用Markdown格式输出。

结构要求：
## 研究背景
## 核心创新点
## 研究方法
## 实验结果
## 研究结论
## 关键词

【文档内容】：
{content}

【摘要】："""
    }
    
    WORK_WEEKLY = {
        "name": "工作周报",
        "sections": [
            "核心事项",
            "关键数据",
            "存在问题",
            "后续计划"
        ],
        "prompt": """请根据以下文档内容生成工作周报摘要，使用Markdown格式输出。

结构要求：
## 核心事项
## 关键数据
## 存在问题
## 后续计划

【文档内容】：
{content}

【摘要】："""
    }
    
    MEETING_MINUTES = {
        "name": "会议纪要",
        "sections": [
            "会议主题",
            "参会人员",
            "会议时间",
            "会议地点",
            "会议内容",
            "决议事项",
            "待办事项"
        ],
        "prompt": """请根据以下文档内容生成会议纪要，使用Markdown格式输出。

结构要求：
## 会议主题
## 参会人员
## 会议时间
## 会议地点
## 会议内容
## 决议事项
## 待办事项

【文档内容】：
{content}

【会议纪要】："""
    }
    
    SUMMARY_LENGTHS = {
        "简短版": {
            "name": "简短版",
            "max_words": 300,
            "prompt_suffix": ""
        },
        "详细版": {
            "name": "详细版",
            "max_words": 1000,
            "prompt_suffix": ""
        }
    }
    
    @classmethod
    def get_template(cls, template_name):
        templates = {
            "学术论文": cls.ACADEMIC_PAPER,
            "工作周报": cls.WORK_WEEKLY,
            "会议纪要": cls.MEETING_MINUTES
        }
        return templates.get(template_name, cls.ACADEMIC_PAPER)
    
    @classmethod
    def get_template_names(cls):
        return ["学术论文", "工作周报", "会议纪要"]
    
    @classmethod
    def get_summary_lengths(cls):
        return ["简短版", "详细版"]
    
    @classmethod
    def get_summary_length_config(cls, length_name):
        return cls.SUMMARY_LENGTHS.get(length_name, cls.SUMMARY_LENGTHS["详细版"])
    
    @classmethod
    def build_prompt(cls, template_name, content, summary_length="详细版"):
        template = cls.get_template(template_name)
        length_config = cls.get_summary_length_config(summary_length)
        
        base_prompt = template["prompt"].format(content=content)
        full_prompt = base_prompt + length_config["prompt_suffix"]
        
        return full_prompt
    
    @classmethod
    def build_translation_prompt(cls, content, target_lang="中文", mode="学术规范", terminology="", bilingual=False):
        terminology_prompt = ""
        if terminology and terminology.strip():
            terminology_prompt = f"请遵循以下术语翻译：\n{terminology}\n\n"
        
        if bilingual:
            format_prompt = "请提供双语对照输出。"
        else:
            format_prompt = "请直接输出翻译结果。"
        
        full_prompt = f"""请将以下文本翻译为{target_lang}。

{terminology_prompt}{format_prompt}

【需要翻译的文本】：
{content}

【译文】："""
        return full_prompt
    
    @classmethod
    def build_ppt_prompt(cls, content, outline_level=3, template_type="学术汇报"):
        full_prompt = f"""请根据以下文档内容生成PPT大纲，使用Markdown格式输出。

大纲层级：{outline_level}级
格式要求：
- # 表示每页标题（一张幻灯片一个 #）
- ## 表示二级标题
- ### 表示三级标题
- #### 表示四级标题
- ##### 表示五级标题
- 每页不超过6个要点
- 每个要点不超过30字

【文档内容】：
{content}

【PPT大纲】："""
        return full_prompt
