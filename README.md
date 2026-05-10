# AI 多模态文档处理工具

一个功能完整的 AI 多模态文档处理工具，支持 PDF 和图片解析、结构化摘要、翻译、PPT 一键生成等功能。

## 功能特性

### 1. 文件上传与解析
- 支持批量上传 PDF、JPG、PNG、JPEG 文件
- PDF 自动提取文字、表格、图片
- 图片使用 PaddleOCR 进行智能识别（支持中文、英文、表格）

### 2. 结构化摘要
- 基于火山引擎大模型生成专业摘要
- 内置学术论文、工作周报、会议纪要三种模板
- 摘要包含：核心论点、研究方法、结论、关键数据

### 3. 批量翻译
- 中英互译
- 支持学术规范和日常办公两种翻译模式
- 保留原文段落结构

### 4. PPT 生成
- 一键从文档内容提炼 PPT 大纲
- 支持自定义大纲层级（2-5级）
- 直接生成可编辑的 .pptx 文件

### 5. 数据导出
- 所有结果支持一键复制
- 支持下载 TXT 和 DOCX 格式

## 系统要求

- Python 3.9 - 3.11
- Windows / macOS / Linux
- 无需 GPU，CPU 即可运行

## 快速开始

### 方式一：一键启动（推荐）

#### Windows 用户：
```bash
双击运行 start.bat
```

#### macOS / Linux 用户：
```bash
chmod +x start.sh
./start.sh
```

### 方式二：手动运行

#### 1. 创建虚拟环境
```bash
python -m venv venv
```

#### 2. 激活虚拟环境

Windows:
```bash
venv\Scripts\activate
```

macOS / Linux:
```bash
source venv/bin/activate
```

#### 3. 安装依赖
```bash
pip install -r requirements.txt
```

#### 4. 运行程序
```bash
python app.py
```

#### 5. 访问界面
打开浏览器访问：http://127.0.0.1:7860

## 使用说明

### 1. 获取 API Key
1. 访问 [火山引擎控制台](https://console.volcengine.com/ark/)
2. 注册账号并登录
3. 创建接入点（Endpoint），获取接入点 ID（如 ep-xxxxxx）
4. 获取 API Key

### 2. 配置 API Key
在工具界面左侧输入您的 API Key，点击"配置 API Key"

### 3. 上传文件
- 点击"上传 PDF 或图片"按钮
- 支持选择多个文件
- 点击"解析文件"开始处理

### 4. 使用功能
- **结构化摘要**：选择模板，点击"生成摘要"
- **批量翻译**：选择目标语言和模式，点击"开始翻译"
- **PPT 生成**：设置大纲层级，点击"生成 PPT"

### 5. 导出结果
- 点击"复制"按钮复制内容
- 点击"下载 TXT"或"下载 DOCX"保存文件

## 项目结构

```
AI DOC TOOL/
├── app.py              # 主程序入口，Gradio 界面
├── config.py           # 配置文件
├── pdf_parser.py       # PDF 解析模块
├── ocr_engine.py       # OCR 识别模块
├── llm_client.py       # 大模型接口模块
├── ppt_generator.py    # PPT 生成模块
├── templates.py        # 模板模块
├── file_handler.py     # 文件处理模块
├── requirements.txt    # 依赖包列表
├── start.bat           # Windows 启动脚本
├── start.sh            # macOS/Linux 启动脚本
├── README.md           # 说明文档
├── temp/               # 临时文件目录（自动创建）
└── output/             # 输出文件目录（自动创建）
```

## 常见问题

### Q: PaddleOCR 下载模型失败怎么办？
A: 首次运行时 PaddleOCR 会自动下载模型，请确保网络连接正常。如果下载失败，可以手动下载模型放到指定目录。

### Q: 支持哪些 PDF 格式？
A: 支持所有标准 PDF 文件，包括扫描版 PDF（通过 OCR 识别）。

### Q: 文件大小有限制吗？
A: 建议单个文件不超过 50MB，过大的文件可能会导致处理时间较长。

### Q: 翻译准确率如何？
A: 使用火山引擎大模型，翻译准确率较高，尤其适合学术和办公场景。

### Q: 如何修改模型接入点？
A: 在 `config.py` 文件中修改 `MODEL_NAME` 为您的接入点 ID（ep-xxxxxx格式）。

## 技术栈

- **Web 界面**: Gradio
- **PDF 处理**: PyMuPDF (fitz)
- **OCR 识别**: PaddleOCR
- **大模型**: 火山引擎 (OpenAI 兼容格式)
- **文本处理**: LangChain
- **PPT 生成**: python-pptx
- **文档生成**: python-docx

## 许可证

本项目仅供学习和研究使用。

## 更新日志

### v1.0.0
- 初始版本发布
- 支持 PDF 和图片解析
- 支持结构化摘要生成
- 支持批量翻译
- 支持 PPT 一键生成
