# utils/audio_utils.py

import librosa
import numpy as np
import soundfile as sf
import io
import warnings
from pathlib import Path
import wave
import struct

warnings.filterwarnings('ignore')

# Global flag for ffmpeg availability
FFMPEG_AVAILABLE = False
FFMPEG_PATH = None

def check_ffmpeg():
    """Check if ffmpeg is available."""
    global FFMPEG_AVAILABLE, FFMPEG_PATH
    
    import subprocess
    import shutil
    
    # Method 1: Check using shutil.which (safest)
    ffmpeg_which = shutil.which('ffmpeg')
    if ffmpeg_which:
        FFMPEG_PATH = ffmpeg_which
        FFMPEG_AVAILABLE = True
        print(f"[AudioProcessor] ✓ Found ffmpeg: {ffmpeg_which}")
        return True
    
    # Method 2: Check local tools folder
    local_paths = [
        Path('tools/ffmpeg/bin/ffmpeg.exe'),
        Path('ffmpeg/bin/ffmpeg.exe'),
        Path('C:/ffmpeg/bin/ffmpeg.exe'),
        Path('C:/Program Files/ffmpeg/bin/ffmpeg.exe'),
    ]
    
    for path in local_paths:
        if path.exists():
            FFMPEG_PATH = str(path.absolute())
            FFMPEG_AVAILABLE = True
            print(f"[AudioProcessor] ✓ Found ffmpeg: {path}")
            return True
    
    print("[AudioProcessor] ⚠️  ffmpeg not found")
    print("[AudioProcessor] Recording will work but some formats may not be supported")
    print("[AudioProcessor] To install ffmpeg:")
    print("  Download: https://www.gyan.dev/ffmpeg/builds/")
    print("  Extract to: C:\\ffmpeg")
    print("  Add to PATH: C:\\ffmpeg\\bin")
    
    return False

# Check ffmpeg on import (but don't crash)
try:
    check_ffmpeg()
except Exception as e:
    print(f"[AudioProcessor] ffmpeg check skipped: {e}")


class AudioProcessor:
    """Complete audio processing pipeline for deepfake detection."""
    
    def __init__(self, sample_rate=16000, duration=3, n_mfcc=40, 
                 n_mels=128, hop_length=512, n_fft=2048):
        self.sample_rate = sample_rate
        self.duration = duration
        self.n_mfcc = n_mfcc
        self.n_mels = n_mels
        self.hop_length = hop_length
        self.n_fft = n_fft
        self.max_len = sample_rate * duration
    
    def _read_wav_file(self, file_path):
        """Read WAV file using Python's wave module (most compatible)."""
        try:
            with wave.open(str(file_path), 'rb') as wav_file:
                n_channels = wav_file.getnchannels()
                sampwidth = wav_file.getsampwidth()
                framerate = wav_file.getframerate()
                n_frames = wav_file.getnframes()
                
                print(f"[AudioProcessor] WAV info: {n_channels}ch, {sampwidth*8}bit, {framerate}Hz, {n_frames} frames")
                
                # Read raw frames
                raw_data = wav_file.readframes(n_frames)
                
                # Convert to numpy based on sample width
                if sampwidth == 1:  # 8-bit unsigned
                    audio = np.frombuffer(raw_data, dtype=np.uint8).astype(np.float32)
                    audio = (audio - 128) / 128.0
                elif sampwidth == 2:  # 16-bit signed
                    audio = np.frombuffer(raw_data, dtype=np.int16).astype(np.float32) / 32768.0
                elif sampwidth == 3:  # 24-bit (needs special handling)
                    # Read as bytes and convert to int32
                    audio_bytes = np.frombuffer(raw_data, dtype=np.uint8)
                    # Reshape and convert
                    audio = np.zeros(len(audio_bytes) // 3, dtype=np.float32)
                    for i in range(len(audio)):
                        sample_bytes = audio_bytes[i*3:(i+1)*3]
                        # Convert 24-bit to int32
                        sample = struct.unpack('<i', sample_bytes + b'\x00')[0] >> 8
                        audio[i] = sample / 8388608.0
                elif sampwidth == 4:  # 32-bit
                    audio = np.frombuffer(raw_data, dtype=np.int32).astype(np.float32) / 2147483648.0
                else:
                    print(f"[AudioProcessor] Unsupported sample width: {sampwidth}")
                    return None, None
                
                # Convert to mono if stereo
                if n_channels > 1:
                    audio = audio.reshape(-1, n_channels).mean(axis=1)
                
                # Resample if needed
                if framerate != self.sample_rate:
                    print(f"[AudioProcessor] Resampling from {framerate}Hz to {self.sample_rate}Hz")
                    audio = librosa.resample(audio, orig_sr=framerate, target_sr=self.sample_rate)
                    framerate = self.sample_rate
                
                print(f"[AudioProcessor] ✓ WAV loaded: {len(audio)} samples")
                return audio, framerate
                
        except Exception as e:
            print(f"[AudioProcessor] WAV reading failed: {type(e).__name__}: {e}")
            return None, None
    
    def _try_pydub(self, file_path):
        """Try loading with pydub."""
        try:
            from pydub import AudioSegment
            
            # Set ffmpeg path if available
            if FFMPEG_PATH:
                AudioSegment.converter = FFMPEG_PATH
                AudioSegment.ffmpeg = FFMPEG_PATH
            
            print(f"[AudioProcessor] Trying pydub...")
            audio_segment = AudioSegment.from_file(file_path)
            
            # Convert to mono
            if audio_segment.channels > 1:
                audio_segment = audio_segment.set_channels(1)
            
            # Convert to target sample rate
            if audio_segment.frame_rate != self.sample_rate:
                audio_segment = audio_segment.set_frame_rate(self.sample_rate)
            
            # Convert to numpy array
            samples = np.array(audio_segment.get_array_of_samples())
            
            # Normalize based on sample width
            if audio_segment.sample_width == 1:  # 8-bit
                audio = (samples.astype(np.float32) - 128) / 128.0
            elif audio_segment.sample_width == 2:  # 16-bit
                audio = samples.astype(np.float32) / 32768.0
            elif audio_segment.sample_width == 4:  # 32-bit
                audio = samples.astype(np.float32) / 2147483648.0
            else:
                audio = samples.astype(np.float32) / (np.max(np.abs(samples)) + 1e-8)
            
            print(f"[AudioProcessor] ✓ Pydub loaded: {len(audio)} samples")
            return audio, self.sample_rate
            
        except Exception as e:
            print(f"[AudioProcessor] Pydub failed: {type(e).__name__}")
            return None, None
    
    def _try_ffmpeg_convert(self, file_path):
        """Convert audio using ffmpeg subprocess."""
        if not FFMPEG_AVAILABLE:
            return None, None
        
        import subprocess
        import tempfile
        import os
        
        try:
            # Create temp WAV file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
                temp_wav = tmp.name
            
            print(f"[AudioProcessor] Converting with ffmpeg...")
            
            # Build ffmpeg command
            cmd = [
                FFMPEG_PATH,
                '-y',  # Overwrite
                '-i', str(file_path),  # Input
                '-acodec', 'pcm_s16le',  # PCM 16-bit
                '-ar', str(self.sample_rate),  # Sample rate
                '-ac', '1',  # Mono
                '-loglevel', 'error',  # Less verbose
                temp_wav  # Output
            ]
            
            # Run ffmpeg
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=30
            )
            
            if result.returncode == 0 and Path(temp_wav).exists():
                # Load the converted WAV
                audio, sr = self._read_wav_file(temp_wav)
                
                # Cleanup
                try:
                    os.unlink(temp_wav)
                except:
                    pass
                
                if audio is not None:
                    print(f"[AudioProcessor] ✓ ffmpeg conversion successful")
                    return audio, sr
            
            # Cleanup on failure
            try:
                os.unlink(temp_wav)
            except:
                pass
                
            return None, None
            
        except Exception as e:
            print(f"[AudioProcessor] ffmpeg conversion failed: {type(e).__name__}")
            return None, None
    
    def load_audio(self, file_path):
        """Load audio file with multiple fallback methods."""
        print(f"\n[AudioProcessor] === Loading Audio ===")
        print(f"[AudioProcessor] File: {file_path}")
        
        # Check file exists
        if not Path(file_path).exists():
            print(f"[AudioProcessor] ✗ File not found")
            return None, None
        
        # Check file size
        file_size = Path(file_path).stat().st_size
        print(f"[AudioProcessor] File size: {file_size:,} bytes")
        
        if file_size == 0:
            print(f"[AudioProcessor] ✗ File is empty")
            return None, None
        
        # Get file extension
        file_ext = Path(file_path).suffix.lower()
        print(f"[AudioProcessor] Extension: {file_ext}")
        
        # Method 1: For WAV files, try direct reading first (most reliable)
        if file_ext in ['.wav', '.wave']:
            print("[AudioProcessor] Attempting WAV direct read...")
            audio, sr = self._read_wav_file(file_path)
            if audio is not None:
                return audio, sr
        
        # Method 2: Try librosa (good for many formats)
        try:
            print("[AudioProcessor] Trying librosa...")
            audio, sr = librosa.load(file_path, sr=self.sample_rate, mono=True)
            print(f"[AudioProcessor] ✓ Librosa loaded: {len(audio)} samples")
            return audio, sr
        except Exception as e1:
            print(f"[AudioProcessor] Librosa failed: {type(e1).__name__}")
        
        # Method 3: Try soundfile
        try:
            print("[AudioProcessor] Trying soundfile...")
            audio, sr = sf.read(file_path)
            
            # Convert to mono if stereo
            if len(audio.shape) > 1:
                audio = np.mean(audio, axis=1)
            
            # Convert to float32
            audio = audio.astype(np.float32)
            
            # Resample if needed
            if sr != self.sample_rate:
                audio = librosa.resample(audio, orig_sr=sr, target_sr=self.sample_rate)
                sr = self.sample_rate
            
            print(f"[AudioProcessor] ✓ Soundfile loaded: {len(audio)} samples")
            return audio, sr
            
        except Exception as e2:
            print(f"[AudioProcessor] Soundfile failed: {type(e2).__name__}")
        
        # Method 4: Try ffmpeg conversion
        if FFMPEG_AVAILABLE:
            audio, sr = self._try_ffmpeg_convert(file_path)
            if audio is not None:
                return audio, sr
        
        # Method 5: Try pydub
        audio, sr = self._try_pydub(file_path)
        if audio is not None:
            return audio, sr
        
        print("[AudioProcessor] ✗ All loading methods failed")
        print("[AudioProcessor] Supported formats: WAV (best), MP3, FLAC, OGG")
        print("[AudioProcessor] For WebM support, install ffmpeg")
        
        return None, None
    
    def normalize_audio(self, audio):
        """Normalize audio to [-1, 1] range."""
        if audio is None or len(audio) == 0:
            return audio
        
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val
            print(f"[AudioProcessor] Normalized (max: {max_val:.4f})")
        
        return audio
    
    def remove_silence(self, audio, top_db=20):
        """Remove silence from audio."""
        if audio is None or len(audio) == 0:
            return audio
        
        try:
            original_len = len(audio)
            intervals = librosa.effects.split(audio, top_db=top_db)
            
            if len(intervals) == 0:
                print("[AudioProcessor] No speech detected, keeping full audio")
                return audio
            
            non_silent = np.concatenate([audio[start:end] for start, end in intervals])
            print(f"[AudioProcessor] Silence removed: {original_len} → {len(non_silent)} samples")
            return non_silent
            
        except Exception as e:
            print(f"[AudioProcessor] Silence removal skipped: {e}")
            return audio
    
    def trim_or_pad(self, audio):
        """Trim or pad audio to fixed length."""
        if audio is None:
            return np.zeros(self.max_len)
        
        original_len = len(audio)
        
        if len(audio) > self.max_len:
            audio = audio[:self.max_len]
            print(f"[AudioProcessor] Trimmed: {original_len} → {len(audio)}")
        elif len(audio) < self.max_len:
            padding = self.max_len - len(audio)
            audio = np.pad(audio, (0, padding), mode='constant')
            print(f"[AudioProcessor] Padded: {original_len} → {len(audio)}")
        
        return audio
    
    def extract_mel_spectrogram(self, audio):
        """Extract Mel Spectrogram from audio."""
        try:
            if audio is None or len(audio) == 0:
                print("[AudioProcessor] Cannot extract from empty audio")
                return None
            
            mel_spec = librosa.feature.melspectrogram(
                y=audio,
                sr=self.sample_rate,
                n_mels=self.n_mels,
                hop_length=self.hop_length,
                n_fft=self.n_fft
            )
            
            mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
            print(f"[AudioProcessor] ✓ Mel spectrogram: {mel_spec_db.shape}")
            return mel_spec_db
            
        except Exception as e:
            print(f"[AudioProcessor] Mel extraction failed: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def extract_mfcc(self, audio):
        """Extract MFCC features."""
        try:
            if audio is None or len(audio) == 0:
                return None
            mfcc = librosa.feature.mfcc(
                y=audio, sr=self.sample_rate,
                n_mfcc=self.n_mfcc,
                hop_length=self.hop_length,
                n_fft=self.n_fft
            )
            return mfcc
        except Exception as e:
            print(f"[AudioProcessor] MFCC extraction failed: {e}")
            return None
    
    def extract_chroma(self, audio):
        """Extract Chroma features."""
        try:
            if audio is None or len(audio) == 0:
                return None
            chroma = librosa.feature.chroma_stft(
                y=audio, sr=self.sample_rate,
                hop_length=self.hop_length,
                n_fft=self.n_fft
            )
            return chroma
        except Exception as e:
            print(f"[AudioProcessor] Chroma extraction failed: {e}")
            return None
    
    def extract_spectral_contrast(self, audio):
        """Extract Spectral Contrast."""
        try:
            if audio is None or len(audio) == 0:
                return None
            contrast = librosa.feature.spectral_contrast(
                y=audio, sr=self.sample_rate,
                hop_length=self.hop_length,
                n_fft=self.n_fft
            )
            return contrast
        except Exception as e:
            print(f"[AudioProcessor] Spectral contrast extraction failed: {e}")
            return None
    
    def extract_all_features(self, audio):
        """Extract all features from audio."""
        return {
            'mel_spectrogram': self.extract_mel_spectrogram(audio),
            'mfcc': self.extract_mfcc(audio),
            'chroma': self.extract_chroma(audio),
            'spectral_contrast': self.extract_spectral_contrast(audio)
        }
    
    def preprocess_audio(self, file_path):
        """Complete preprocessing pipeline."""
        try:
            # Step 1: Load
            audio, sr = self.load_audio(file_path)
            if audio is None:
                print("[AudioProcessor] ✗ Loading failed")
                return None
            
            # Step 2: Normalize
            audio = self.normalize_audio(audio)
            
            # Step 3: Remove silence
            audio = self.remove_silence(audio)
            
            # Step 4: Ensure we have audio
            if audio is None or len(audio) == 0:
                print("[AudioProcessor] ⚠️  Empty after silence removal, using random noise")
                audio = np.random.randn(self.sample_rate) * 0.01
            
            # Step 5: Trim/pad to fixed length
            audio = self.trim_or_pad(audio)
            
            # Step 6: Extract Mel Spectrogram
            mel_spec = self.extract_mel_spectrogram(audio)
            
            if mel_spec is None:
                print("[AudioProcessor] ✗ Feature extraction failed")
                return None
            
            print(f"[AudioProcessor] ✓ Preprocessing complete")
            return mel_spec
            
        except Exception as e:
            print(f"[AudioProcessor] ✗ Preprocessing error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def preprocess_for_prediction(self, file_path):
        """Preprocess for model prediction."""
        try:
            # Get mel spectrogram
            mel_spec = self.preprocess_audio(file_path)
            if mel_spec is None:
                return None
            
            # Normalize to [0, 1]
            mel_min = mel_spec.min()
            mel_max = mel_spec.max()
            
            if mel_max - mel_min > 0:
                mel_spec = (mel_spec - mel_min) / (mel_max - mel_min + 1e-8)
            else:
                print("[AudioProcessor] ⚠️  Spectrogram has no variation")
                mel_spec = np.zeros_like(mel_spec)
            
            # Add channel dimension (H, W, C)
            mel_spec = np.expand_dims(mel_spec, axis=-1)
            
            # Add batch dimension (B, H, W, C)
            mel_spec = np.expand_dims(mel_spec, axis=0)
            
            print(f"[AudioProcessor] ✓ Final shape: {mel_spec.shape}")
            print(f"[AudioProcessor] === Loading Complete ===\n")
            
            return mel_spec
            
        except Exception as e:
            print(f"[AudioProcessor] ✗ Prediction preprocessing failed: {e}")
            import traceback
            traceback.print_exc()
            return None


def augment_audio(audio, sr=16000):
    """Data augmentation for training."""
    augmented = [audio]
    
    # Time stretch
    try:
        stretched = librosa.effects.time_stretch(audio, rate=1.1)
        if len(stretched) > len(audio):
            augmented.append(stretched[:len(audio)])
        else:
            augmented.append(np.pad(stretched, (0, len(audio)-len(stretched))))
    except:
        pass
    
    # Pitch shift
    try:
        pitched = librosa.effects.pitch_shift(audio, sr=sr, n_steps=2)
        augmented.append(pitched)
    except:
        pass
    
    # Add noise
    try:
        noise = np.random.randn(len(audio)) * 0.005
        augmented.append(audio + noise)
    except:
        pass
    
    return augmented