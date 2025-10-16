"""
音频录制模块
"""
import wave
import numpy as np
import sounddevice as sd
import config
from datetime import datetime
import os


class AudioRecorder:
    """音频录制器"""
    
    def __init__(self, sample_rate=None, channels=None):
        """
        初始化录音器
        
        Args:
            sample_rate: 采样率
            channels: 声道数
        """
        self.sample_rate = sample_rate or config.SAMPLE_RATE
        self.channels = channels or config.CHANNELS
        self.recording = []
        self.is_recording = False
    
    def record_fixed_duration(self, duration=None, show_progress=True):
        """
        录制固定时长的音频
        
        Args:
            duration: 录制时长（秒）
            show_progress: 是否显示进度
            
        Returns:
            np.ndarray: 录制的音频数据
        """
        duration = duration or config.RECORD_SECONDS
        
        print(f"\n🎙️  开始录音 ({duration}秒)...")
        
        try:
            # 录音
            audio_data = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='int16'
            )
            
            if show_progress:
                # 显示进度
                for i in range(duration):
                    print(f"   录音中... {i+1}/{duration}秒")
                    sd.sleep(1000)  # 等待1秒
            else:
                sd.wait()
            
            print("✓ 录音完成")
            
            return audio_data
            
        except Exception as e:
            print(f"✗ 录音失败: {e}")
            return None
    
    def record_until_silence(self, 
                            silence_threshold=None, 
                            silence_duration=None,
                            max_duration=30):
        """
        录制音频直到检测到静音
        
        Args:
            silence_threshold: 静音阈值
            silence_duration: 静音持续时间（秒）
            max_duration: 最大录音时长（秒）
            
        Returns:
            np.ndarray: 录制的音频数据
        """
        silence_threshold = silence_threshold or config.SILENCE_THRESHOLD
        silence_duration = silence_duration or config.SILENCE_DURATION
        min_duration = config.MIN_RECORDING_DURATION if hasattr(config, 'MIN_RECORDING_DURATION') else 1.0
        
        print(f"\n🎙️  开始录音（说完后请保持安静）...")
        print(f"   静音阈值: {silence_threshold}, 静音时长: {silence_duration}秒")
        print(f"   最小录音时长: {min_duration}秒")
        
        self.recording = []
        self.is_recording = True
        silence_frames = 0
        silence_frames_threshold = int(silence_duration * self.sample_rate / config.CHUNK_SIZE)
        min_frames = int(min_duration * self.sample_rate / config.CHUNK_SIZE)
        total_frames = 0
        max_frames = int(max_duration * self.sample_rate / config.CHUNK_SIZE)
        max_volume = 0  # 记录最大音量
        
        try:
            def callback(indata, frames, time_info, status):
                nonlocal silence_frames, total_frames, max_volume
                
                if status:
                    print(f"状态: {status}")
                
                if self.is_recording:
                    # 保存音频数据
                    self.recording.append(indata.copy())
                    total_frames += 1
                    
                    # 计算音量（RMS）- 添加错误处理
                    try:
                        volume_squared = np.mean(np.abs(indata.astype(np.float32))**2)
                        volume = np.sqrt(volume_squared) if volume_squared >= 0 else 0
                        # 确保volume是有效数值
                        if np.isnan(volume) or np.isinf(volume):
                            volume = 0
                    except:
                        volume = 0
                    
                    max_volume = max(max_volume, volume)
                    
                    # 计算当前录音时长
                    current_duration = total_frames * config.CHUNK_SIZE / self.sample_rate
                    
                    # 显示实时状态
                    try:
                        volume_bars = int(min(volume / 100, 50))  # 最多50个条
                        volume_bar = "█" * volume_bars
                    except:
                        volume_bar = ""
                    
                    print(f"   [{current_duration:.1f}s] 音量: {volume:.0f} {volume_bar}    ", end='\r')
                    
                    # 只在达到最小录音时长后才检测静音
                    if total_frames >= min_frames:
                        # 检测静音（确保volume是有效数值）
                        if volume > 0 and volume < silence_threshold:
                            silence_frames += 1
                            if silence_frames >= silence_frames_threshold:
                                print(f"\n✓ 检测到静音，停止录音（最大音量: {max_volume:.0f}）          ")
                                self.is_recording = False
                        elif volume >= silence_threshold:
                            silence_frames = 0
                    else:
                        # 未达到最小时长，重置静音计数
                        silence_frames = 0
                    
                    # 检查最大时长
                    if total_frames >= max_frames:
                        print(f"\n✓ 达到最大录音时长 ({max_duration}秒)")
                        self.is_recording = False
            
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='int16',
                callback=callback,
                blocksize=config.CHUNK_SIZE
            ):
                while self.is_recording:
                    sd.sleep(100)
            
            if self.recording:
                audio_data = np.concatenate(self.recording, axis=0)
                print(f"✓ 录音完成，总时长: {len(audio_data)/self.sample_rate:.2f}秒")
                return audio_data
            else:
                print("⚠ 没有录制到音频")
                return None
                
        except KeyboardInterrupt:
            print("\n录音被中断")
            self.is_recording = False
            if self.recording:
                return np.concatenate(self.recording, axis=0)
            return None
            
        except Exception as e:
            print(f"✗ 录音失败: {e}")
            self.is_recording = False
            return None
    
    def save_audio(self, audio_data, filename=None):
        """
        保存音频到文件
        
        Args:
            audio_data: 音频数据
            filename: 文件名（可选，默认自动生成）
            
        Returns:
            str: 保存的文件路径
        """
        if audio_data is None or len(audio_data) == 0:
            print("⚠ 没有音频数据可保存")
            return None
        
        try:
            # 生成文件名
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"recording_{timestamp}.wav"
            
            # 确保有.wav扩展名
            if not filename.endswith('.wav'):
                filename += '.wav'
            
            # 完整路径
            if config.ENABLE_AUDIO_SAVE:
                filepath = os.path.join(config.AUDIO_SAVE_DIR, filename)
            else:
                filepath = filename
            
            # 保存为WAV文件
            with wave.open(filepath, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(self.sample_rate)
                wf.writeframes(audio_data.tobytes())
            
            print(f"💾 音频已保存: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"✗ 保存音频失败: {e}")
            return None
    
    def stop_recording(self):
        """停止录音"""
        self.is_recording = False


if __name__ == "__main__":
    # 测试音频录制
    print("=" * 50)
    print("音频录制测试")
    print("=" * 50)
    
    recorder = AudioRecorder()
    
    # 测试固定时长录音
    print("\n[测试1] 固定时长录音")
    audio1 = recorder.record_fixed_duration(duration=3)
    if audio1 is not None:
        recorder.save_audio(audio1, "test_fixed.wav")
    
    # 测试静音检测录音
    print("\n[测试2] 静音检测录音")
    audio2 = recorder.record_until_silence()
    if audio2 is not None:
        recorder.save_audio(audio2, "test_silence.wav")
    
    print("\n测试完成!")

