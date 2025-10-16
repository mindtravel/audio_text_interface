"""
配置文件
"""
import os

# ==================== 路径配置 ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

# ==================== 唤醒词配置 ====================
WAKE_WORD = "笨笨"  # 唤醒词
WAKE_WORD_ALTERNATIVES = ["本本", "奔奔"]  # 备选（考虑识别误差）

# Vosk 模型配置
VOSK_MODEL_PATH = os.path.join(MODELS_DIR, "vosk-model-small-cn-0.22")
VOSK_MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip"

# ==================== 语音识别配置 ====================
# Whisper 模型大小: tiny, base, small, medium, large
WHISPER_MODEL_SIZE = "small"  # base模型平衡性能和精度
WHISPER_LANGUAGE = "zh"  # 中文

# ==================== 文字转语音配置 ====================
TTS_RATE = 150  # 语速 (词/分钟)
TTS_VOLUME = 0.9  # 音量 (0.0-1.0)
TTS_VOICE_INDEX = 0  # 语音索引（0为默认，可根据系统调整）
TTS_SAVE_TO_FILE = True  # WSL环境：保存为文件而不是直接播放
TTS_AUTO_PLAY = True  # 保存后自动播放音频文件

# ==================== 音频配置 ====================
SAMPLE_RATE = 16000  # 采样率
CHANNELS = 1  # 单声道
CHUNK_SIZE = 4000  # 每次读取的音频块大小

# 录音配置
RECORD_SECONDS = 5  # 录音时长（秒）
SILENCE_THRESHOLD = 200  # 静音阈值（降低以避免过早停止）
SILENCE_DURATION = 2.5  # 静音持续时间（秒）后停止录音（增加等待时间）
MIN_RECORDING_DURATION = 1.0  # 最小录音时长（秒），避免过早停止

# ==================== 其他配置 ====================
DEBUG = True  # 调试模式
ENABLE_AUDIO_SAVE = True  # 是否保存音频文件
AUDIO_SAVE_DIR = os.path.join(BASE_DIR, "recordings")
TTS_OUTPUT_DIR = os.path.join(BASE_DIR, "tts_output")  # TTS音频输出目录

# 创建必要的目录
os.makedirs(MODELS_DIR, exist_ok=True)
if ENABLE_AUDIO_SAVE:
    os.makedirs(AUDIO_SAVE_DIR, exist_ok=True)
os.makedirs(TTS_OUTPUT_DIR, exist_ok=True)

