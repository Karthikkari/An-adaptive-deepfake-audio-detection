# backend/predictor.py

import tensorflow as tf
from tensorflow.keras import models
import numpy as np
from pathlib import Path
import json
import hashlib
from datetime import datetime
import sys
sys.path.append(str(Path(__file__).parent.parent))

from backend.preprocessing import AudioPreprocessor
from utils.visualization import AudioVisualizer
from config import MODEL_CONFIG, MODELS_DIR


def convert_to_python_types(obj):
    """Convert NumPy types to Python native types for JSON serialization."""
    if isinstance(obj, dict):
        return {key: convert_to_python_types(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_python_types(item) for item in obj]
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.float32, np.float64)):
        return float(obj)
    elif isinstance(obj, (np.int32, np.int64)):
        return int(obj)
    elif isinstance(obj, (np.bool_)):
        return bool(obj)
    elif isinstance(obj, np.generic):
        return obj.item()
    else:
        return obj


class CorrectionDatabase:
    """
    Stores user corrections so the system remembers 
    when a prediction was wrong and uses the corrected label.
    Also accumulates corrections for model fine-tuning.
    """
    
    def __init__(self, db_path=None):
        if db_path is None:
            db_path = MODELS_DIR / 'corrections.json'
        
        self.db_path = Path(db_path)
        self.corrections = {}      # audio_hash -> correction info
        self.correction_samples = []  # accumulated samples for fine-tuning
        self.load()
    
    def _compute_audio_hash(self, mel_spec):
        """Compute a hash of the mel spectrogram for identification."""
        # Use a perceptual hash - similar audio will have similar hashes
        if mel_spec is None:
            return None
        
        # Flatten and quantize
        flat = mel_spec.flatten()
        # Take every 10th value to make it robust to small changes
        sampled = flat[::10]
        # Quantize to 8 bins
        quantized = np.digitize(sampled, np.linspace(sampled.min(), sampled.max(), 8))
        
        # Create hash
        hash_input = quantized.tobytes()
        return hashlib.md5(hash_input).hexdigest()
    
    def _compute_similarity(self, mel_spec1, mel_spec2):
        """Compute similarity between two mel spectrograms."""
        try:
            # Ensure same shape
            min_shape = (
                min(mel_spec1.shape[0], mel_spec2.shape[0]),
                min(mel_spec1.shape[1], mel_spec2.shape[1])
            )
            
            s1 = mel_spec1[:min_shape[0], :min_shape[1]].flatten()
            s2 = mel_spec2[:min_shape[0], :min_shape[1]].flatten()
            
            # Cosine similarity
            dot = np.dot(s1, s2)
            norm1 = np.linalg.norm(s1)
            norm2 = np.linalg.norm(s2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            return float(dot / (norm1 * norm2))
        except:
            return 0.0
    
    def add_correction(self, mel_spec, predicted_label, correct_label, generator_name=None):
        """Add a correction to the database."""
        audio_hash = self._compute_audio_hash(mel_spec)
        
        if audio_hash is None:
            return False
        
        self.corrections[audio_hash] = {
            'predicted': predicted_label,
            'correct': correct_label,
            'generator': generator_name,
            'timestamp': datetime.now().isoformat(),
            'mel_spec_shape': list(mel_spec.shape)
        }
        
        # Store the actual mel spectrogram for fine-tuning
        label_int = 1 if correct_label.lower() == 'fake' else 0
        self.correction_samples.append({
            'mel_spec': mel_spec.tolist(),
            'label': label_int,
            'hash': audio_hash
        })
        
        self.save()
        
        print(f"[CorrectionDB] Added correction: {predicted_label} → {correct_label}")
        print(f"[CorrectionDB] Total corrections: {len(self.corrections)}")
        print(f"[CorrectionDB] Total samples for fine-tuning: {len(self.correction_samples)}")
        
        return True
    
    def check_correction(self, mel_spec, similarity_threshold=0.95):
        """
        Check if this audio has been corrected before.
        Returns (has_correction, correct_label, confidence) tuple.
        """
        audio_hash = self._compute_audio_hash(mel_spec)
        
        if audio_hash is None:
            return False, None, 0.0
        
        # Direct hash match
        if audio_hash in self.corrections:
            correction = self.corrections[audio_hash]
            print(f"[CorrectionDB] ✓ Found exact correction: {correction['correct']}")
            return True, correction['correct'], 1.0
        
        # Check similarity with stored corrections
        for sample in self.correction_samples:
            try:
                stored_mel = np.array(sample['mel_spec'])
                
                # Quick shape check
                if stored_mel.shape != mel_spec.shape:
                    # Try to compare anyway with truncation
                    pass
                
                similarity = self._compute_similarity(
                    mel_spec.squeeze() if len(mel_spec.shape) > 2 else mel_spec,
                    stored_mel.squeeze() if len(stored_mel.shape) > 2 else stored_mel
                )
                
                if similarity > similarity_threshold:
                    label = 'Fake' if sample['label'] == 1 else 'Real'
                    print(f"[CorrectionDB] ✓ Found similar correction (sim={similarity:.3f}): {label}")
                    return True, label, float(similarity)
                    
            except Exception as e:
                continue
        
        return False, None, 0.0
    
    def get_fine_tuning_data(self):
        """Get accumulated correction samples for fine-tuning."""
        if not self.correction_samples:
            return None, None
        
        X = []
        y = []
        
        for sample in self.correction_samples:
            X.append(np.array(sample['mel_spec']))
            y.append(sample['label'])
        
        return np.array(X), np.array(y)
    
    def get_stats(self):
        """Get correction statistics."""
        return {
            'total_corrections': len(self.corrections),
            'total_samples': len(self.correction_samples),
            'corrections': {
                k: {
                    'predicted': v['predicted'],
                    'correct': v['correct'],
                    'timestamp': v['timestamp']
                } for k, v in list(self.corrections.items())[-10:]
            }
        }
    
    def save(self):
        """Save corrections to disk."""
        try:
            # Save corrections metadata (without large mel specs)
            metadata = {
                'corrections': self.corrections,
                'sample_count': len(self.correction_samples)
            }
            
            with open(self.db_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            # Save samples separately as numpy
            if self.correction_samples:
                samples_path = self.db_path.with_suffix('.npz')
                
                X = [np.array(s['mel_spec']) for s in self.correction_samples]
                y = [s['label'] for s in self.correction_samples]
                hashes = [s['hash'] for s in self.correction_samples]
                
                np.savez(
                    samples_path,
                    X=np.array(X, dtype=object),
                    y=np.array(y),
                    hashes=np.array(hashes)
                )
            
            print(f"[CorrectionDB] Saved {len(self.corrections)} corrections")
            
        except Exception as e:
            print(f"[CorrectionDB] Save error: {e}")
    
    def load(self):
        """Load corrections from disk."""
        try:
            if self.db_path.exists():
                with open(self.db_path, 'r') as f:
                    metadata = json.load(f)
                
                self.corrections = metadata.get('corrections', {})
                
                # Load samples
                samples_path = self.db_path.with_suffix('.npz')
                if samples_path.exists():
                    data = np.load(samples_path, allow_pickle=True)
                    X = data['X']
                    y = data['y']
                    hashes = data['hashes']
                    
                    self.correction_samples = []
                    for i in range(len(y)):
                        self.correction_samples.append({
                            'mel_spec': X[i].tolist() if isinstance(X[i], np.ndarray) else X[i],
                            'label': int(y[i]),
                            'hash': str(hashes[i])
                        })
                
                print(f"[CorrectionDB] Loaded {len(self.corrections)} corrections")
            else:
                print(f"[CorrectionDB] No existing corrections found")
                
        except Exception as e:
            print(f"[CorrectionDB] Load error: {e}")
            self.corrections = {}
            self.correction_samples = []


class DeepfakePredictor:
    """Main predictor class for deepfake audio detection."""
    
    def __init__(self):
        self.preprocessor = AudioPreprocessor()
        self.visualizer = AudioVisualizer()
        self.model = None
        self.adaptive_system = None
        self.correction_db = CorrectionDatabase()
        self._load_models()
    
    def _load_models(self):
        """Load all models."""
        model_paths = [
            MODELS_DIR / 'cnn_bilstm_model.h5',
            MODELS_DIR / 'cnn_lstm_model.h5',
            MODELS_DIR / 'cnn_model.h5'
        ]
        
        for model_path in model_paths:
            if model_path.exists():
                try:
                    self.model = models.load_model(str(model_path))
                    print(f"✓ Loaded model: {model_path.name}")
                    break
                except Exception as e:
                    print(f"✗ Failed to load {model_path}: {e}")
        
        if self.model is None:
            print("⚠️  No trained model found. Creating default.")
            self._create_default_model()
        
        # Initialize adaptive learning system
        try:
            from oneshot_learning.adaptive_update import AdaptiveLearningSystem
            self.adaptive_system = AdaptiveLearningSystem()
            if Path(MODELS_DIR / 'adaptation_state.json').exists():
                self.adaptive_system.load_state()
                print("✓ Loaded adaptive learning system")
            else:
                print("✓ Initialized new adaptive learning system")
        except Exception as e:
            print(f"⚠️  Adaptive system not available: {e}")
            self.adaptive_system = None
        
        # Print correction database status
        stats = self.correction_db.get_stats()
        print(f"✓ Correction database: {stats['total_corrections']} corrections loaded")
    
    def _create_default_model(self):
        """Create a default model."""
        try:
            from training.train_cnn_bilstm import create_cnn_bilstm_model, compile_model
            self.model = create_cnn_bilstm_model()
            self.model = compile_model(self.model)
        except Exception as e:
            print(f"✗ Could not create default model: {e}")
    
    def predict(self, audio_path):
        """Predict if audio is real or deepfake."""
        print(f"\n[Predictor] === Starting prediction ===")
        print(f"[Predictor] Audio file: {audio_path}")
        
        try:
            # Check file
            if not Path(audio_path).exists():
                return {'success': False, 'error': f'File not found: {audio_path}'}
            
            file_size = Path(audio_path).stat().st_size
            if file_size == 0:
                return {'success': False, 'error': 'Audio file is empty'}
            
            # Preprocess
            mel_spec = self.preprocessor.preprocess_file(audio_path)
            if mel_spec is None:
                return {'success': False, 'error': 'Failed to preprocess audio.'}
            
            print(f"[Predictor] Preprocessed shape: {mel_spec.shape}")
            
            # ============================================
            # Step 1: Check correction database FIRST
            # ============================================
            has_correction, corrected_label, correction_confidence = \
                self.correction_db.check_correction(mel_spec)
            
            # backend/predictor.py

            # Inside the predict method, fix the correction section:

            if has_correction and corrected_label:
                print(f"[Predictor] ✓ Found user correction: {corrected_label}")
                
                # Use the corrected label
                label = corrected_label
                confidence = correction_confidence
                
                # FIX: Set probabilities based on corrected label
                if label.lower() == 'fake':
                    prob_real = 0.0
                    prob_fake = 1.0
                    confidence = 1.0
                else:
                    prob_real = 1.0
                    prob_fake = 0.0
                    confidence = 1.0
                
                # Capitalize label properly
                label = 'Fake' if label.lower() == 'fake' else 'Real'
                
                # Still get model prediction for logging
                model_prediction = self.model.predict(mel_spec, verbose=0)
                model_class = int(np.argmax(model_prediction[0]))
                model_label = 'Fake' if model_class == 1 else 'Real'
                model_conf = float(model_prediction[0][model_class])
                
                print(f"[Predictor] Model says: {model_label} ({model_conf:.2%})")
                print(f"[Predictor] Using correction: {label} (100%)")
                
                was_corrected = True
            else:
                # ============================================
                # Step 2: Use model prediction
                # ============================================
                model_prediction = self.model.predict(mel_spec, verbose=0)
                
                predicted_class = int(np.argmax(model_prediction[0]))
                confidence = float(model_prediction[0][predicted_class])
                
                label = 'Fake' if predicted_class == 1 else 'Real'
                prob_real = float(model_prediction[0][0])
                prob_fake = float(model_prediction[0][1])
                
                # ============================================
                # Step 3: Check adaptive system (ensemble)
                # ============================================
                if self.adaptive_system:
                    try:
                        adaptive_pred, adaptive_conf = self.adaptive_system.ensemble_predict(mel_spec)
                        
                        if adaptive_pred and adaptive_conf > 0.6:
                            # Blend predictions
                            main_weight = 0.5
                            adaptive_weight = 0.5
                            
                            main_fake_score = prob_fake
                            adaptive_fake_score = adaptive_conf if adaptive_pred == 'Fake' else (1 - adaptive_conf)
                            
                            blended_fake = main_weight * main_fake_score + adaptive_weight * adaptive_fake_score
                            
                            label = 'Fake' if blended_fake > 0.5 else 'Real'
                            confidence = blended_fake if label == 'Fake' else (1 - blended_fake)
                            prob_fake = float(blended_fake)
                            prob_real = float(1 - blended_fake)
                            
                            print(f"[Predictor] Adaptive blend: {label} ({confidence:.2%})")
                    except Exception as e:
                        print(f"[Predictor] Adaptive warning: {e}")
                
                was_corrected = False
                print(f"[Predictor] Prediction: {label} ({confidence:.2%})")
            
            # Get visualizations
            visualizations = {}
            try:
                features = self.preprocessor.get_all_features(audio_path)
                audio = self.preprocessor.get_raw_audio(audio_path)
                
                if features is not None and audio is not None:
                    visualizations = {
                        'waveform': self.visualizer.plot_waveform(audio),
                        'mel_spectrogram': self.visualizer.plot_mel_spectrogram(
                            features['mel_spectrogram']
                        ),
                        'mfcc': self.visualizer.plot_mfcc(features['mfcc']),
                    }
            except Exception as e:
                print(f"[Predictor] Visualization warning: {e}")
            
            # New generator check (only for Fake)
            is_new_generator = False
            if label == 'Fake' and self.adaptive_system:
                try:
                    is_new, dist = self.adaptive_system.detect_new_generator(mel_spec)
                    is_new_generator = bool(is_new)
                except:
                    pass
            
            result = {
                'success': True,
                'prediction': label,
                'confidence': float(confidence),
                'probabilities': {
                    'real': float(prob_real),
                    'fake': float(prob_fake)
                },
                'visualizations': visualizations,
                'potential_new_generator': bool(is_new_generator) if label == 'Fake' else False,
                'was_corrected': was_corrected,
                'correction_info': f'This prediction was corrected by user feedback.' if was_corrected else None
            }
            
            print(f"[Predictor] === Prediction complete ===\n")
            return convert_to_python_types(result)
            
        except Exception as e:
            print(f"[Predictor] ✗ Error: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': f'Prediction error: {str(e)}'}
    
    def adapt_model(self, audio_path, true_label, generator_name=None):
        """Adapt model with new sample."""
        print(f"\n[Predictor] === Adapting Model ===")
        print(f"[Predictor] Audio: {audio_path}")
        print(f"[Predictor] Correct label: {true_label}")
        
        try:
            # Preprocess
            mel_spec = self.preprocessor.preprocess_file(audio_path)
            if mel_spec is None:
                return {'success': False, 'error': 'Failed to preprocess audio'}
            
            # Get current model prediction
            model_prediction = self.model.predict(mel_spec, verbose=0)
            predicted_class = int(np.argmax(model_prediction[0]))
            predicted_label = 'Fake' if predicted_class == 1 else 'Real'
            
            print(f"[Predictor] Model predicted: {predicted_label}")
            print(f"[Predictor] Correct label: {true_label}")
            
            # Add to correction database
            self.correction_db.add_correction(
                mel_spec, 
                predicted_label, 
                true_label,
                generator_name
            )
            
            # Update adaptive system
            if self.adaptive_system:
                label_int = 1 if true_label.lower() == 'fake' else 0
                success, message = self.adaptive_system.adapt_one_shot(
                    mel_spec, label_int, generator_name
                )
                self.adaptive_system.save_state()
                print(f"[Predictor] Adaptive: {message}")
            
            # Try to fine-tune the model if we have enough corrections
            fine_tune_message = self._try_fine_tune()
            
            result = {
                'success': True,
                'message': f'Correction saved! The system will now recognize similar audio as {true_label.upper()}. {fine_tune_message}',
                'adaptation_status': self.get_adaptation_status()
            }
            
            print(f"[Predictor] ✓ Adaptation complete\n")
            return convert_to_python_types(result)
            
        except Exception as e:
            print(f"[Predictor] ✗ Adaptation error: {e}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': str(e)}
    
    def _try_fine_tune(self, min_samples=5):
        """
        Try to fine-tune the model with accumulated corrections.
        Only runs when we have enough correction samples.
        """
        X, y = self.correction_db.get_fine_tuning_data()
        
        if X is None or len(X) < min_samples:
            remaining = min_samples - (len(X) if X is not None else 0)
            return f"({remaining} more corrections needed for model update)"
        
        try:
            print(f"[Predictor] Fine-tuning with {len(X)} correction samples...")
            
            # Ensure correct shapes
            if len(X.shape) == 3:
                X = np.expand_dims(X, axis=-1)
            
            y = np.array(y).flatten().astype(np.int32)
            
            # Fine-tune with very low learning rate
            from tensorflow.keras.optimizers import Adam
            
            self.model.compile(
                optimizer=Adam(learning_rate=0.00001),
                loss='sparse_categorical_crossentropy',
                metrics=['accuracy']
            )
            
            self.model.fit(
                X, y,
                epochs=3,
                batch_size=min(len(X), 8),
                verbose=0
            )
            
            # Save updated model
            self.model.save(str(MODELS_DIR / 'cnn_bilstm_model.h5'))
            
            print(f"[Predictor] ✓ Model fine-tuned with {len(X)} samples")
            return f"Model updated with {len(X)} correction samples!"
            
        except Exception as e:
            print(f"[Predictor] Fine-tuning error: {e}")
            return ""
    
    def get_adaptation_status(self):
        """Get current adaptation status."""
        status = {
            'known_generators': {},
            'adaptation_history': [],
            'total_adaptations': 0,
            'corrections': self.correction_db.get_stats()
        }
        
        if self.adaptive_system:
            try:
                adaptive_status = self.adaptive_system.get_adaptation_status()
                status.update(adaptive_status)
            except:
                pass
        
        return convert_to_python_types(status)
    
    def ensemble_predict(self, audio_path):
        """Ensemble prediction."""
        return self.predict(audio_path)
    
    def predict_from_bytes(self, audio_bytes, filename="audio.wav"):
        """Predict from audio bytes."""
        import tempfile
        import os
        
        suffix = Path(filename).suffix or '.wav'
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
        
        try:
            return self.predict(tmp_path)
        finally:
            try:
                os.unlink(tmp_path)
            except:
                pass