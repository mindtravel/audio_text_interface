"""
唤醒词检测模块 - 使用Vosk进行关键词监听
"""
import json
import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import config


class WakeWordDetector:
    """唤醒词检测器"""
    
    def __init__(self, model_path=None, wake_word=None):
        """
        初始化唤醒词检测器
        
        Args:
            model_path: Vosk模型路径
            wake_word: 唤醒词
        """
        self.model_path = model_path or config.VOSK_MODEL_PATH
        self.wake_word = wake_word or config.WAKE_WORD
        self.wake_word_alternatives = config.WAKE_WORD_ALTERNATIVES
        
        # 所有可能的唤醒词（包括主词和备选词）
        self.all_wake_words = [self.wake_word] + self.wake_word_alternatives
        
        self.sample_rate = config.SAMPLE_RATE
        self.is_listening = False
        self.audio_queue = queue.Queue()
        
        # 初始化模型
        self._init_model()
        
    def _init_model(self):
        """初始化Vosk模型"""
        try:
            print(f"正在加载Vosk模型: {self.model_path}")
            self.model = Model(self.model_path)
            
            # 创建识别器
            self.recognizer = KaldiRecognizer(self.model, self.sample_rate)
            
            # 设置为关键词识别模式（提高响应速度）
            # 如果模型支持，可以只识别特定词汇
            print(f"✓ Vosk模型加载成功，等待唤醒词: {self.wake_word}")
            
        except Exception as e:
            print(f"✗ 加载Vosk模型失败: {e}")
            print(f"提示: 请确保已下载Vosk中文模型到: {self.model_path}")
            raise
    
    def _audio_callback(self, indata, frames, time_info, status):
        """音频回调函数"""
        if status:
            print(f"音频状态: {status}")
        self.audio_queue.put(bytes(indata))
    
    def listen_for_wake_word(self, callback=None, timeout=None):
        """
        监听唤醒词
        
        Args:
            callback: 检测到唤醒词后的回调函数
            timeout: 超时时间（秒），None表示持续监听
            
        Returns:
            bool: 是否检测到唤醒词
        """
        print(f"\n🎤 开始监听唤醒词 '{self.wake_word}'...")
        print("   (说出唤醒词以激活录音)")
        
        self.is_listening = True
        detected = False
        
        try:
            with sd.RawInputStream(
                samplerate=self.sample_rate,
                blocksize=config.CHUNK_SIZE,
                dtype='int16',
                channels=config.CHANNELS,
                callback=self._audio_callback
            ):
                while self.is_listening:
                    # 从队列获取音频数据
                    data = self.audio_queue.get()
                    
                    # 进行识别
                    if self.recognizer.AcceptWaveform(data):
                        result = json.loads(self.recognizer.Result())
                        text = result.get('text', '').strip()
                        
                        if config.DEBUG and text:
                            print(f"[检测] {text}")
                        
                        # 检查是否包含唤醒词
                        if self._check_wake_word(text):
                            print(f"\n✓ 检测到唤醒词: {text}")
                            detected = True
                            self.is_listening = False
                            
                            if callback:
                                callback()
                            break
                    else:
                        # 部分结果（可选）
                        partial = json.loads(self.recognizer.PartialResult())
                        partial_text = partial.get('partial', '').strip()
                        
                        if config.DEBUG and partial_text:
                            # 检查部分结果中的唤醒词
                            if self._check_wake_word(partial_text):
                                print(f"\n✓ 检测到唤醒词: {partial_text}")
                                detected = True
                                self.is_listening = False
                                
                                if callback:
                                    callback()
                                break
                                
        except KeyboardInterrupt:
            print("\n监听已中断")
            self.is_listening = False
        except Exception as e:
            print(f"✗ 监听错误: {e}")
            self.is_listening = False
            
        return detected
    
    def _check_wake_word(self, text):
        """
        检查文本中是否包含唤醒词
        
        Args:
            text: 识别的文本
            
        Returns:
            bool: 是否包含唤醒词
        """
        text = text.lower().replace(' ', '')
        
        for word in self.all_wake_words:
            if word.lower() in text:
                return True
        return False
    
    def stop(self):
        """停止监听"""
        self.is_listening = False
        print("停止监听唤醒词")
    
    def reset(self):
        """重置识别器"""
        self.recognizer = KaldiRecognizer(self.model, self.sample_rate)
        # 清空队列
        while not self.audio_queue.empty():
            self.audio_queue.get()


if __name__ == "__main__":
    # 测试唤醒词检测
    detector = WakeWordDetector()
    
    print("=" * 50)
    print("唤醒词检测测试")
    print("=" * 50)
    
    def on_wake_word_detected():
        print(">>> 唤醒词检测回调被触发!")
    
    detector.listen_for_wake_word(callback=on_wake_word_detected)

