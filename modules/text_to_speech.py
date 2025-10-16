"""
文字转语音模块 - 使用gTTS（备用方案，适用于WSL）
"""
import os
from datetime import datetime
import subprocess
import platform
import config


class TextToSpeech:
    """文字转语音转换器（使用gTTS）"""
    
    def __init__(self, rate=None, volume=None, voice_index=None):
        """
        初始化TTS引擎
        
        Args:
            rate: 语速（gTTS不支持，保留接口兼容性）
            volume: 音量（gTTS不支持，保留接口兼容性）
            voice_index: 语音索引（gTTS不支持，保留接口兼容性）
        """
        self.rate = rate or config.TTS_RATE
        self.volume = volume or config.TTS_VOLUME
        self.voice_index = voice_index or config.TTS_VOICE_INDEX
        
        self._init_engine()
    
    def _init_engine(self):
        """初始化TTS引擎"""
        try:
            print("正在初始化gTTS引擎...")
            from gtts import gTTS
            self.gTTS = gTTS
            print("✓ gTTS引擎初始化成功")
            print("⚠ 注意: gTTS需要网络连接（首次使用）")
            
        except ImportError:
            print("✗ gTTS未安装")
            print("请运行: pip install gtts")
            raise
        except Exception as e:
            print(f"✗ 初始化gTTS引擎失败: {e}")
            raise
    
    def speak(self, text, block=True):
        """
        朗读文本（通过生成文件并播放）
        
        Args:
            text: 要朗读的文本
            block: 是否阻塞等待朗读完成（保留接口兼容性）
        """
        if not text:
            print("⚠ 没有要朗读的文本")
            return
        
        try:
            print(f"\n🔊 正在生成语音: {text}")
            
            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"tts_{timestamp}.mp3"
            filepath = os.path.join(config.TTS_OUTPUT_DIR, filename)
            
            # 生成TTS（使用中文）
            tts = self.gTTS(text=text, lang='zh-cn', slow=False)
            tts.save(filepath)
            
            if not os.path.exists(filepath):
                print(f"✗ 音频文件生成失败")
                return
            
            print(f"✓ 音频文件已生成: {filepath}")
            
            # 自动播放
            if config.TTS_AUTO_PLAY:
                self._play_audio_file(filepath)
            
        except Exception as e:
            print(f"✗ 生成语音失败: {e}")
            print(f"💬 文本内容: {text}")
    
    def _play_audio_file(self, filepath):
        """
        播放音频文件（跨平台）
        
        Args:
            filepath: 音频文件路径
        """
        try:
            print(f"▶ 播放音频...")
            
            # 检测操作系统
            system = platform.system()
            
            # 在WSL中，转换路径为Windows路径
            if 'microsoft' in platform.uname().release.lower() or os.path.exists('/mnt/c'):
                # WSL环境：转换为Windows路径
                if filepath.startswith('/mnt/'):
                    # /mnt/c/... -> C:\...
                    win_path = filepath.replace('/mnt/', '', 1)
                    drive_letter = win_path[0].upper()
                    win_path = f"{drive_letter}:" + win_path[1:].replace('/', '\\')
                else:
                    # 相对路径，需要转换
                    abs_path = os.path.abspath(filepath)
                    if abs_path.startswith('/mnt/'):
                        win_path = abs_path.replace('/mnt/', '', 1)
                        drive_letter = win_path[0].upper()
                        win_path = f"{drive_letter}:" + win_path[1:].replace('/', '\\')
                    else:
                        win_path = filepath
                
                # 使用Windows媒体播放器
                print(f"   使用Windows播放器播放: {win_path}")
                # 使用Windows Media Player或默认播放器
                subprocess.run(['cmd.exe', '/c', 'start', '', win_path], 
                             check=False, capture_output=True)
                print("✓ 已发送到Windows播放器")
                
            elif system == 'Linux':
                # Linux环境
                players = ['mpg123', 'ffplay', 'mplayer']
                for player in players:
                    try:
                        subprocess.run([player, filepath], check=True, capture_output=True)
                        print("✓ 播放完成")
                        return
                    except (subprocess.CalledProcessError, FileNotFoundError):
                        continue
                print("⚠ 未找到音频播放器，文件已保存但无法播放")
                
            elif system == 'Darwin':
                # macOS
                subprocess.run(['afplay', filepath], check=True)
                print("✓ 播放完成")
                
            elif system == 'Windows':
                # Windows原生
                os.startfile(filepath)
                print("✓ 播放完成")
                
        except Exception as e:
            print(f"⚠ 播放音频失败: {e}")
            print(f"   音频文件已保存在: {filepath}")
            print("   您可以手动打开播放")
    
    def save_to_file(self, text, filename):
        """
        将文本保存为音频文件
        
        Args:
            text: 要转换的文本
            filename: 输出文件名
        """
        try:
            print(f"\n💾 正在保存音频: {filename}")
            tts = self.gTTS(text=text, lang='zh-cn', slow=False)
            tts.save(filename)
            print(f"✓ 音频已保存到: {filename}")
            
        except Exception as e:
            print(f"✗ 保存音频失败: {e}")
    
    def list_voices(self):
        """列出所有可用的语音"""
        print("\ngTTS可用语言:")
        print("=" * 60)
        print("[0] zh-cn - 中文（简体）")
        print("[1] zh-tw - 中文（繁体）")
        print("[2] en - 英语")
        print()
    
    def stop(self):
        """停止当前朗读"""
        # gTTS生成文件，无需停止
        pass
    
    # 以下方法保留接口兼容性
    def set_rate(self, rate):
        """设置语速（gTTS不支持）"""
        print("⚠ gTTS不支持设置语速")
    
    def set_volume(self, volume):
        """设置音量（gTTS不支持）"""
        print("⚠ gTTS不支持设置音量")
    
    def set_voice_by_index(self, index):
        """通过索引设置语音（gTTS不支持）"""
        print("⚠ gTTS不支持设置语音")


if __name__ == "__main__":
    # 测试文字转语音
    print("=" * 50)
    print("文字转语音测试 (gTTS)")
    print("=" * 50)
    
    try:
        tts = TextToSpeech()
        
        # 列出可用语音
        tts.list_voices()
        
        # 测试朗读
        test_text = "你好，这是一个文字转语音测试。"
        tts.speak(test_text)
        
        print("\n测试完成!")
    except Exception as e:
        print(f"\n测试失败: {e}")

