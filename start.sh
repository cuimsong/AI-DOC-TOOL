#!/bin/bash
echo "========================================"
echo "    AI 多模态文档处理工具 - 启动脚本"
echo "========================================"
echo ""

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "[1/5] 创建虚拟环境..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "错误：创建虚拟环境失败，请确保已安装 Python 3.9-3.11"
        exit 1
    fi
fi

echo "[2/5] 激活虚拟环境..."
source venv/bin/activate

echo "[3/5] 检查依赖..."
python -c "import gradio" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[4/5] 安装依赖包..."
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    if [ $? -ne 0 ]; then
        echo "错误：安装依赖失败"
        exit 1
    fi
else
    echo "[4/5] 依赖已安装，跳过"
fi

echo ""
echo "[5/5] 启动服务..."
echo ""
echo "========================================"
echo " 服务启动成功！"
echo " 请在浏览器中打开以下地址："
echo " http://127.0.0.1:7860"
echo "========================================"
echo ""

python app.py
