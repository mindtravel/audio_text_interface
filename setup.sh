#!/bin/bash
# WSL环境配置脚本 - 音频文字接口系统

set -e  # 遇到错误立即退出

echo "=========================================="
echo "🚀 开始配置WSL环境"
echo "=========================================="

# 1. 更新系统包
echo ""
echo "📦 [1/5] 更新系统包..."
sudo apt-get update

# 2. 安装系统依赖
echo ""
echo "📦 [2/5] 安装系统依赖..."
sudo apt-get install -y \
    portaudio19-dev \
    python3-pyaudio \
    ffmpeg \
    espeak \
    espeak-data \
    libespeak1 \
    libespeak-dev \
    wget \
    unzip

# 3. 安装Python包
echo ""
echo "📦 [3/5] 安装Python依赖..."
pip install --upgrade pip
pip install -r requirements.txt

# 4. 下载Vosk中文模型
echo ""
echo "📦 [4/5] 下载Vosk中文模型..."
MODEL_DIR="models"
MODEL_NAME="vosk-model-small-cn-0.22"
MODEL_URL="https://alphacephei.com/vosk/models/${MODEL_NAME}.zip"

mkdir -p $MODEL_DIR

if [ ! -d "$MODEL_DIR/$MODEL_NAME" ]; then
    echo "正在下载Vosk模型（约50MB）..."
    cd $MODEL_DIR
    wget -q --show-progress $MODEL_URL
    echo "正在解压模型..."
    unzip -q ${MODEL_NAME}.zip
    rm ${MODEL_NAME}.zip
    cd ..
    echo "✓ Vosk模型下载完成"
else
    echo "✓ Vosk模型已存在，跳过下载"
fi

# 5. 创建必要目录
echo ""
echo "📦 [5/5] 创建项目目录..."
mkdir -p recordings
mkdir -p tts_output

# 完成
echo ""
echo "=========================================="
echo "✅ 环境配置完成！"
echo "=========================================="
echo ""
echo "📝 快速开始："
echo "   python main.py          # 启动程序"
echo "   python main.py --test   # 测试模块"
echo "   python main.py --once   # 运行一次"
echo ""
echo "⚙️  配置文件：config.py"
echo "=========================================="


