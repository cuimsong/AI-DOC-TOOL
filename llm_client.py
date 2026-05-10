from openai import OpenAI
from langchain.text_splitter import RecursiveCharacterTextSplitter

class LLMClient:
    def __init__(self, api_key, base_url="https://open.bigmodel.cn/api/paas/v4", model="glm-4-flash"):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=120.0,
            max_retries=1
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1500,
            chunk_overlap=100
        )
    
    def compact_text(self, text, max_length=8000):
        if len(text) <= max_length:
            return text
        
        lines = text.split('\n')
        compacted = []
        current_length = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if current_length + len(line) + 1 > max_length:
                break
            
            compacted.append(line)
            current_length += len(line) + 1
        
        return '\n'.join(compacted)
    
    def chat(self, messages, temperature=0.3, max_tokens=2000):
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"API调用错误: {str(e)}"
    
    def translate_chunk(self, content, target_lang="中文", mode="学术规范", terminology="", bilingual=False):
        from templates import Templates
        
        content = self.compact_text(content, 2000)
        
        prompt = Templates.build_translation_prompt(
            content=content,
            target_lang=target_lang,
            mode=mode,
            terminology=terminology,
            bilingual=bilingual
        )
        
        messages = [
            {"role": "system", "content": "你是一个专业的翻译助手，擅长中英互译。请直接翻译以下文本内容。"},
            {"role": "user", "content": prompt}
        ]
        return self.chat(messages, temperature=0.2, max_tokens=2500)
    
    def translate(self, content, target_lang="中文", mode="学术规范", terminology="", bilingual=False):
        content = self.compact_text(content, 6000)
        content_length = len(content)
        
        if content_length <= 1500:
            return self.translate_chunk(content, target_lang, mode, terminology, bilingual)
        
        chunks = self.text_splitter.split_text(content)
        results = []
        
        for i, chunk in enumerate(chunks[:4]):
            chunk_result = self.translate_chunk(chunk, target_lang, mode, terminology, bilingual)
            if "API调用错误" in chunk_result:
                return chunk_result
            results.append(chunk_result)
        
        return "\n\n".join(results)
    
    def generate_structured_summary(self, content, template_name="学术论文", summary_length="详细版"):
        from templates import Templates
        
        content = self.compact_text(content, 5000)
        
        prompt = Templates.build_prompt(template_name, content, summary_length)
        
        messages = [
            {"role": "system", "content": "你是一个专业的文档摘要助手。"},
            {"role": "user", "content": prompt}
        ]
        return self.chat(messages, temperature=0.3, max_tokens=2000)
    
    def generate_ppt_outline(self, content, outline_level=3, template_type="学术汇报"):
        from templates import Templates
        
        content = self.compact_text(content, 4000)
        
        prompt = Templates.build_ppt_prompt(
            content=content,
            outline_level=outline_level,
            template_type=template_type
        )
        
        messages = [
            {"role": "system", "content": "你是一个专业的PPT大纲生成助手。"},
            {"role": "user", "content": prompt}
        ]
        return self.chat(messages, temperature=0.3, max_tokens=2000)
