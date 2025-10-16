"""
音频-文字接口模块
"""
from .wake_word_detector import WakeWordDetector
from .speech_to_text import SpeechToText
from .text_to_speech import TextToSpeech
from .audio_recorder import AudioRecorder

__all__ = [
    'WakeWordDetector',
    'SpeechToText',
    'TextToSpeech',
    'AudioRecorder'
]

