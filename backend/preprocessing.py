# backend/preprocessing.py

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from utils.audio_utils import AudioProcessor
from config import AUDIO_CONFIG
import numpy as np
import tempfile
import os

class AudioPreprocessor:
    """Audio preprocessing for the backend API."""
    
    def __init__(self):
        self.processor = AudioProcessor(
            sample_rate=AUDIO_CONFIG['sample_rate'],
            duration=AUDIO_CONFIG['duration'],
            n_mfcc=AUDIO_CONFIG['n_mfcc'],
            n_mels=AUDIO_CONFIG['n_mels'],
            hop_length=AUDIO_CONFIG['hop_length'],
            n_fft=AUDIO_CONFIG['n_fft']
        )
    
    def preprocess_file(self, file_path):
        """Preprocess an audio file for model input."""
        try:
            print(f"[Preprocessing] File: {file_path}")
            
            # Check if file exists
            if not Path(file_path).exists():
                print(f"[Preprocessing] File not found: {file_path}")
                return None
            
            # Check file size
            file_size = Path(file_path).stat().st_size
            print(f"[Preprocessing] File size: {file_size} bytes")
            
            if file_size == 0:
                print("[Preprocessing] File is empty")
                return None
            
            # Preprocess
            mel_spec = self.processor.preprocess_for_prediction(file_path)
            
            if mel_spec is None:
                print("[Preprocessing] Failed to preprocess")
                return None
            
            print(f"[Preprocessing] Success! Output shape: {mel_spec.shape}")
            return mel_spec
            
        except Exception as e:
            print(f"[Preprocessing] Error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def preprocess_bytes(self, audio_bytes, filename="temp.wav"):
        """Preprocess audio from bytes."""
        print(f"[Preprocessing] From bytes, size: {len(audio_bytes)}")
        
        # Save to temporary file
        suffix = Path(filename).suffix or '.wav'
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
        
        try:
            mel_spec = self.preprocess_file(tmp_path)
            return mel_spec
        except Exception as e:
            print(f"[Preprocessing] Error with bytes: {e}")
            return None
        finally:
            # Clean up temp file
            try:
                os.unlink(tmp_path)
            except:
                pass
    
    def get_raw_audio(self, file_path):
        """Get raw audio for visualization."""
        try:
            audio, sr = self.processor.load_audio(file_path)
            if audio is None:
                return None
            
            audio = self.processor.normalize_audio(audio)
            audio = self.processor.remove_silence(audio)
            audio = self.processor.trim_or_pad(audio)
            return audio
        except Exception as e:
            print(f"Error getting raw audio: {e}")
            return None
    
    def get_all_features(self, file_path):
        """Get all features for analysis."""
        try:
            audio = self.get_raw_audio(file_path)
            if audio is None:
                return None
            
            features = self.processor.extract_all_features(audio)
            return features
        except Exception as e:
            print(f"Error extracting features: {e}")
            return None