"""
语音转文字模块 - 使用Whisper进行高精度语音识别
"""
import whisper
import numpy as np
import config


class SpeechToText:
    """语音转文字转换器"""
    
    def __init__(self, model_size=None, language=None):
        """
        初始化语音识别器
        
        Args:
            model_size: Whisper模型大小 (tiny, base, small, medium, large)
            language: 语言代码
        """
        self.model_size = model_size or config.WHISPER_MODEL_SIZE
        self.language = language or config.WHISPER_LANGUAGE
        self.model = None
        
        self._load_model()
    
    def _load_model(self):
        """加载Whisper模型"""
        try:
            print(f"正在加载Whisper模型 ({self.model_size})...")
            self.model = whisper.load_model(self.model_size)
            print(f"✓ Whisper模型加载成功")
        except Exception as e:
            print(f"✗ 加载Whisper模型失败: {e}")
            raise
    
    def transcribe_audio_file(self, audio_path, verbose=False):
        """
        转录音频文件
        
        Args:
            audio_path: 音频文件路径
            verbose: 是否显示详细信息
            
        Returns:
            str: 识别的文本
        """
        try:
            print(f"\n🎯 正在识别音频: {audio_path}")
            
            result = self.model.transcribe(
                audio_path,
                language=self.language,
                verbose=verbose,
                fp16=False  # 使用FP32以获得更好的兼容性
            )
            
            text = result['text'].strip()
            
            if config.DEBUG:
                print(f"[识别结果] {text}")
            
            return text
            
        except Exception as e:
            print(f"✗ 音频识别失败: {e}")
            return ""
    
    def transcribe_audio_data(self, audio_data, sample_rate=None, verbose=False):
        """
        转录音频数据（numpy数组）
        
        Args:
            audio_data: 音频数据（numpy数组）
            sample_rate: 采样率
            verbose: 是否显示详细信息
            
        Returns:
            str: 识别的文本
        """
        try:
            sample_rate = sample_rate or config.SAMPLE_RATE
            
            print(f"\n🎯 正在识别音频数据...")
            
            # 确保数据是float32格式，范围在[-1, 1]
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
            
            # 如果数据范围不在[-1, 1]，进行归一化
            if np.abs(audio_data).max() > 1.0:
                audio_data = audio_data / np.abs(audio_data).max()
            
            result = self.model.transcribe(
                audio_data,
                language=self.language,
                verbose=verbose,
                fp16=False
            )
            
            text = result['text'].strip()
            
            if config.DEBUG:
                print(f"[识别结果] {text}")
            
            return text
            
        except Exception as e:
            print(f"✗ 音频识别失败: {e}")
            return ""
    
    def get_available_models(self):
        """获取可用的模型列表"""
        return ["tiny", "base", "small", "medium", "large"]
    
    def change_model(self, model_size):
        """
        更改模型大小
        
        Args:
            model_size: 新的模型大小
        """
        if model_size not in self.get_available_models():
            print(f"✗ 无效的模型大小: {model_size}")
            print(f"可用模型: {', '.join(self.get_available_models())}")
            return False
        
        self.model_size = model_size
        self._load_model()
        return True


if __name__ == "__main__":
    # 测试语音转文字
    import sys
    
    print("=" * 50)
    print("语音转文字测试")
    print("=" * 50)
    
    stt = SpeechToText()
    
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
        text = stt.transcribe_audio_file(audio_file, verbose=True)
        print(f"\n最终结果: {text}")
    else:
        print("用法: python speech_to_text.py <音频文件路径>")

