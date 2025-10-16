# 🎙️ 音频-文字接口系统

一个完全离线的音频-文字交互系统，支持语音唤醒、语音识别和语音合成功能。

## ✨ 功能特性

- 🎯 **语音唤醒**: 通过说出"笨笨"激活系统
- 🗣️ **语音转文字**: 使用Whisper进行高精度中文语音识别
- 🔊 **文字转语音**: 使用pyttsx3进行离线语音合成
- 🔒 **完全离线**: 所有功能均可离线运行，保护隐私
- 📝 **自动录音**: 智能检测语音结束（静音检测）

## 🏗️ 技术架构

```
用户语音 → 唤醒词检测(Vosk) → 自动录音 → 
语音识别(Whisper) → 文字显示 → 语音合成(pyttsx3) → 播放
```

### 核心技术栈

- **唤醒词检测**: Vosk (轻量级、支持中文关键词)
- **语音识别**: OpenAI Whisper (高精度、多语言)
- **语音合成**: pyttsx3 (离线、跨平台)
- **音频处理**: sounddevice, numpy

## 📋 系统要求

- Python 3.8+
- Linux / macOS / Windows
- 麦克风设备
- 扬声器/耳机

## 🚀 快速开始

### 1. 创建Conda环境

```bash
# 创建新的conda环境
conda create -n audio_interface python=3.10 -y
conda activate audio_interface
```

### 2. 运行环境配置脚本（已经在wsl上验证）
```bash
# 创建新的conda环境
./setup.sh
```

### 3. 运行程序

```bash
python main.py
```

## 📖 使用方法

### 基本使用

1. 启动程序：
```bash
python main.py
```

2. 等待提示 "🎤 等待唤醒词: '笨笨'"

3. 对着麦克风说 **"笨笨"**

4. 听到提示后，说出你想识别的内容

5. 保持安静2秒，系统会自动识别并播放结果

### 命令行参数

```bash
# 正常运行（循环模式）
python main.py

# 只运行一次
python main.py --once

# 测试各个模块
python main.py --test

# 调试模式（显示详细信息）
python main.py --debug

# 使用不同的Whisper模型
python main.py --model small    # 可选: tiny, base, small, medium, large
```

### 配置选项

编辑 `config.py` 可以自定义：

```python
# 唤醒词配置
WAKE_WORD = "笨笨"  # 修改为你想要的唤醒词

# Whisper模型大小（影响精度和速度）
WHISPER_MODEL_SIZE = "base"  # tiny < base < small < medium < large

# TTS配置
TTS_RATE = 150      # 语速（词/分钟）
TTS_VOLUME = 0.9    # 音量（0.0-1.0）

# 录音配置
SILENCE_THRESHOLD = 500    # 静音阈值（数值越大越不敏感）
SILENCE_DURATION = 2.0     # 静音持续时间（秒）

# 音频保存
ENABLE_AUDIO_SAVE = True   # 是否保存录音文件
```

## 🗂️ 项目结构

```
audio_text_interface/
├── main.py                     # 主程序入口
├── config.py                   # 配置文件
├── requirements.txt            # Python依赖
├── README.md                   # 说明文档
├── setup.sh                    # 安装脚本
├── INSTALL.md                  # 安装指南
├── modules/                    # 核心模块
│   ├── __init__.py
│   ├── wake_word_detector.py   # 唤醒词检测
│   ├── speech_to_text.py       # 语音转文字
│   ├── text_to_speech.py       # 文字转语音
│   └── audio_recorder.py       # 音频录制
├── models/                     # 模型文件目录
│   └── vosk-model-small-cn-0.22/
└── recordings/                 # 录音保存目录（自动创建）
```

## 🔧 常见问题

### 1. 提示找不到Vosk模型

**解决**: 确认模型路径正确
```bash
ls -la /root/audio_text_interface/models/vosk-model-small-cn-0.22/
```

### 2. 麦克风无法录音

**解决**: 测试麦克风
```bash
python -m sounddevice
```

### 3. pyttsx3无法播放语音

**解决**: 安装espeak
```bash
sudo apt-get install espeak
```

### 4. 唤醒词识别不准确

**解决**: 在 `config.py` 中添加备选词
```python
WAKE_WORD_ALTERNATIVES = ["本本", "奔奔", "笨笨"]
```

### 5. 静音检测太敏感/不敏感

**解决**: 在 `config.py` 中调整参数
```python
SILENCE_THRESHOLD = 500    # 增大=更不敏感，减小=更敏感
SILENCE_DURATION = 2.0     # 静音多久后停止（秒）
```

## 🎯 Whisper模型选择

| 模型 | 大小 | 内存占用 | 速度 | 精度 | 推荐场景 |
|------|------|----------|------|------|----------|
| tiny | 39M | ~1GB | 最快 | ⭐⭐⭐ | 测试/低配置 |
| base | 74M | ~1GB | 快 | ⭐⭐⭐⭐ | **推荐日常使用** |
| small | 244M | ~2GB | 中等 | ⭐⭐⭐⭐⭐ | 高精度需求 |
| medium | 769M | ~5GB | 慢 | ⭐⭐⭐⭐⭐ | 专业应用 |
| large | 1550M | ~10GB | 很慢 | ⭐⭐⭐⭐⭐ | 最高精度 |

## 🧪 测试功能

### 测试TTS语音
```bash
python modules/text_to_speech.py
```

### 测试录音
```bash
python modules/audio_recorder.py
```

### 测试Whisper识别
```bash
python modules/speech_to_text.py test.wav
```

### 测试唤醒词检测
```bash
python modules/wake_word_detector.py
```

## 📄 许可证

本项目仅供学习和研究使用。

使用的开源项目：
- [Vosk](https://github.com/alphacep/vosk-api) - Apache 2.0
- [Whisper](https://github.com/openai/whisper) - MIT
- [pyttsx3](https://github.com/nateshmbhat/pyttsx3) - MPL 2.0

## 🤝 贡献

欢迎提交问题和改进建议！

---

**祝使用愉快！** 🎉

