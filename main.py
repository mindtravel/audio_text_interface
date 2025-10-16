#!/usr/bin/env python3
"""
音频-文字接口主程序

功能：
1. 通过唤醒词"笨笨"激活录音
2. 将语音转换为文字
3. 将文字转换为语音播放
"""

import sys
import os
import argparse
from colorama import init, Fore, Style

# 初始化colorama
init(autoreset=True)

# 添加模块路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from modules import WakeWordDetector, SpeechToText, TextToSpeech, AudioRecorder


class AudioTextInterface:
    """音频-文字接口主类"""
    
    def __init__(self):
        """初始化接口"""
        self.wake_detector = None
        self.stt = None
        self.tts = None
        self.recorder = None
        self.is_running = False
        
    def initialize(self):
        """初始化所有模块"""
        print(Fore.CYAN + "=" * 60)
        print(Fore.CYAN + "🎙️  音频-文字接口系统")
        print(Fore.CYAN + "=" * 60)
        print()
        
        try:
            # 1. 初始化唤醒词检测器
            print(Fore.YELLOW + "📌 [1/4] 初始化唤醒词检测器...")
            self.wake_detector = WakeWordDetector()
            print()
            
            # 2. 初始化语音转文字
            print(Fore.YELLOW + "📌 [2/4] 初始化语音识别引擎...")
            self.stt = SpeechToText()
            print()
            
            # 3. 初始化文字转语音
            print(Fore.YELLOW + "📌 [3/4] 初始化语音合成引擎...")
            self.tts = TextToSpeech()
            print()
            
            # 4. 初始化录音器
            print(Fore.YELLOW + "📌 [4/4] 初始化录音器...")
            self.recorder = AudioRecorder()
            print(Fore.GREEN + "✓ 录音器初始化成功")
            print()
            
            print(Fore.GREEN + "=" * 60)
            print(Fore.GREEN + "✓ 所有模块初始化成功!")
            print(Fore.GREEN + "=" * 60)
            return True
            
        except Exception as e:
            print(Fore.RED + f"\n✗ 初始化失败: {e}")
            print(Fore.YELLOW + "\n请检查:")
            print("  1. 是否已下载Vosk模型")
            print("  2. 是否已安装所有依赖")
            print("  3. 麦克风是否正常工作")
            return False
    
    def run_once(self):
        """运行一次完整流程"""
        try:
            # 1. 监听唤醒词
            print(Fore.CYAN + "\n" + "=" * 60)
            print(Fore.CYAN + f"🎤 等待唤醒词: '{config.WAKE_WORD}'")
            print(Fore.CYAN + "=" * 60)
            
            detected = self.wake_detector.listen_for_wake_word()
            
            if not detected:
                return False
            
            # 重置识别器
            self.wake_detector.reset()
            
            # 2. 录音
            print(Fore.YELLOW + "\n" + "-" * 60)
            audio_data = self.recorder.record_until_silence()
            
            if audio_data is None or len(audio_data) == 0:
                print(Fore.RED + "⚠ 没有录制到有效音频")
                return True
            
            # 3. 保存音频（可选）
            audio_file = None
            if config.ENABLE_AUDIO_SAVE:
                audio_file = self.recorder.save_audio(audio_data)
            
            # 4. 语音转文字
            print(Fore.YELLOW + "\n" + "-" * 60)
            
            if audio_file:
                text = self.stt.transcribe_audio_file(audio_file)
            else:
                # 将int16转换为float32
                import numpy as np
                audio_float = audio_data.astype(np.float32) / 32768.0
                text = self.stt.transcribe_audio_data(audio_float)
            
            if not text:
                print(Fore.RED + "⚠ 未能识别出文字")
                return True
            
            # 5. 显示识别结果
            print(Fore.YELLOW + "\n" + "-" * 60)
            print(Fore.GREEN + "📝 识别结果:")
            print(Fore.WHITE + Style.BRIGHT + f"   「{text}」")
            
            # 6. 文字转语音
            print(Fore.YELLOW + "\n" + "-" * 60)
            self.tts.speak(text)
            
            print(Fore.CYAN + "\n" + "=" * 60)
            print(Fore.GREEN + "✓ 处理完成!")
            print(Fore.CYAN + "=" * 60)
            
            return True
            
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n\n操作被中断")
            return False
        except Exception as e:
            print(Fore.RED + f"\n✗ 运行错误: {e}")
            import traceback
            if config.DEBUG:
                traceback.print_exc()
            return True
    
    def run_loop(self):
        """循环运行"""
        print(Fore.GREEN + "\n▶ 开始运行...")
        print(Fore.YELLOW + "   (按 Ctrl+C 退出)\n")
        
        self.is_running = True
        
        try:
            while self.is_running:
                if not self.run_once():
                    break
                    
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n\n程序已停止")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """清理资源"""
        print(Fore.CYAN + "\n正在清理资源...")
        
        if self.wake_detector:
            self.wake_detector.stop()
        
        if self.tts:
            self.tts.stop()
        
        print(Fore.GREEN + "✓ 清理完成")
    
    def test_modules(self):
        """测试各个模块"""
        print(Fore.CYAN + "\n" + "=" * 60)
        print(Fore.CYAN + "🧪 模块测试")
        print(Fore.CYAN + "=" * 60)
        
        # 测试TTS
        print(Fore.YELLOW + "\n[测试1] 文字转语音")
        print("正在测试TTS...")
        self.tts.speak("你好，这是一个测试。")
        
        # 测试录音
        print(Fore.YELLOW + "\n[测试2] 录音功能")
        print("将录制3秒音频...")
        audio = self.recorder.record_fixed_duration(duration=3, show_progress=True)
        if audio is not None:
            print(Fore.GREEN + "✓ 录音测试成功")
        
        # 列出可用语音
        print(Fore.YELLOW + "\n[测试3] 可用语音列表")
        self.tts.list_voices()
        
        print(Fore.CYAN + "\n" + "=" * 60)
        print(Fore.GREEN + "✓ 测试完成")
        print(Fore.CYAN + "=" * 60)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='音频-文字接口系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                    # 正常运行
  %(prog)s --test             # 测试模块
  %(prog)s --once             # 只运行一次
  %(prog)s --debug            # 调试模式
        """
    )
    
    parser.add_argument('--test', action='store_true',
                       help='测试各个模块')
    parser.add_argument('--once', action='store_true',
                       help='只运行一次（不循环）')
    parser.add_argument('--debug', action='store_true',
                       help='启用调试模式')
    parser.add_argument('--model', type=str, default=None,
                       help=f'Whisper模型大小 (默认: {config.WHISPER_MODEL_SIZE})')
    
    args = parser.parse_args()
    
    # 设置调试模式
    if args.debug:
        config.DEBUG = True
    
    # 设置模型
    if args.model:
        config.WHISPER_MODEL_SIZE = args.model
    
    # 创建接口实例
    interface = AudioTextInterface()
    
    # 初始化
    if not interface.initialize():
        sys.exit(1)
    
    # 根据参数运行
    if args.test:
        interface.test_modules()
    elif args.once:
        interface.run_once()
    else:
        interface.run_loop()


if __name__ == "__main__":
    main()

