# utils/visualization.py

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import librosa.display
import io
import base64
from PIL import Image

class AudioVisualizer:
    """Visualization utilities for audio analysis."""
    
    def __init__(self, sample_rate=16000, hop_length=512):
        self.sample_rate = sample_rate
        self.hop_length = hop_length
    
    def plot_waveform(self, audio, title="Waveform"):
        """Plot audio waveform."""
        fig, ax = plt.subplots(figsize=(12, 4))
        librosa.display.waveshow(audio, sr=self.sample_rate, ax=ax)
        ax.set_title(title)
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Amplitude")
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def plot_mel_spectrogram(self, mel_spec, title="Mel Spectrogram"):
        """Plot Mel Spectrogram."""
        fig, ax = plt.subplots(figsize=(12, 4))
        img = librosa.display.specshow(
            mel_spec,
            x_axis='time',
            y_axis='mel',
            sr=self.sample_rate,
            hop_length=self.hop_length,
            ax=ax,
            cmap='magma'
        )
        fig.colorbar(img, ax=ax, format='%+2.0f dB')
        ax.set_title(title)
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def plot_mfcc(self, mfcc, title="MFCC"):
        """Plot MFCC features."""
        fig, ax = plt.subplots(figsize=(12, 4))
        img = librosa.display.specshow(
            mfcc,
            x_axis='time',
            ax=ax,
            cmap='coolwarm'
        )
        fig.colorbar(img, ax=ax)
        ax.set_title(title)
        ax.set_ylabel("MFCC Coefficients")
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def plot_prediction_result(self, prediction, confidence, is_fake):
        """Create a visual representation of prediction."""
        fig, ax = plt.subplots(figsize=(8, 6))
        
        colors = ['#2ecc71', '#e74c3c']  # Green for Real, Red for Fake
        labels = ['Real', 'Fake']
        values = [1-confidence, confidence] if is_fake else [confidence, 1-confidence]
        
        bars = ax.barh(labels, values, color=colors, height=0.5)
        ax.set_xlim(0, 1)
        ax.set_xlabel('Confidence')
        ax.set_title(f'Prediction: {prediction}')
        
        # Add percentage labels
        for bar, val in zip(bars, values):
            ax.text(val + 0.02, bar.get_y() + bar.get_height()/2,
                   f'{val*100:.1f}%', va='center')
        
        plt.tight_layout()
        return self._fig_to_base64(fig)
    
    def _fig_to_base64(self, fig):
        """Convert matplotlib figure to base64 string."""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        return img_base64
    
    def create_analysis_report(self, audio, mel_spec, mfcc, prediction, confidence):
        """Create a complete analysis report with multiple visualizations."""
        report = {
            'waveform': self.plot_waveform(audio),
            'mel_spectrogram': self.plot_mel_spectrogram(mel_spec),
            'mfcc': self.plot_mfcc(mfcc),
            'prediction_chart': self.plot_prediction_result(
                prediction, 
                confidence, 
                prediction == 'Fake'
            )
        }
        return report