# oneshot_learning/adaptive_update.py

import tensorflow as tf
from tensorflow.keras import models
import numpy as np
from pathlib import Path
import json
from datetime import datetime
import sys
sys.path.append(str(Path(__file__).parent.parent))

from config import MODELS_DIR


def convert_to_serializable(obj):
    """Convert objects to JSON serializable format."""
    if isinstance(obj, dict):
        return {key: convert_to_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_serializable(item) for item in obj]
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.float32, np.float64)):
        return float(obj)
    elif isinstance(obj, (np.int32, np.int64)):
        return int(obj)
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, np.generic):
        return obj.item()
    elif isinstance(obj, datetime):
        return obj.isoformat()
    else:
        return obj


class AdaptiveLearningSystem:
    """Adaptive Learning System for handling new deepfake generators."""
    
    def __init__(self, base_model_path=None):
        if base_model_path is None:
            base_model_path = MODELS_DIR / 'cnn_bilstm_model.h5'
        
        self.base_model_path = Path(base_model_path)
        self.siamese_trainer = None
        self.proto_net = None
        
        # Track known generators
        self.known_generators = {
            'real': {'samples': 0, 'last_update': None},
            'fake_standard': {'samples': 0, 'last_update': None}
        }
        
        # Adaptation history
        self.adaptation_history = []
        
        # Thresholds
        self.confidence_threshold = 0.7
        self.adaptation_threshold = 0.5
        
        # Initialize models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize or load adaptive learning models."""
        try:
            from oneshot_learning.siamese_model import SiameseTrainer
            from oneshot_learning.prototypical_network import PrototypicalNetwork
            
            # Try to load Siamese trainer
            siamese_path = MODELS_DIR / 'siamese_model.h5'
            if siamese_path.exists():
                try:
                    temp_model = models.load_model(str(siamese_path), compile=False)
                    input_shape = temp_model.input[0].shape[1:]
                    self.siamese_trainer = SiameseTrainer(input_shape=input_shape)
                    self.siamese_trainer.load_models()
                    print("✓ Loaded Siamese model")
                except Exception as e:
                    print(f"⚠️  Could not load Siamese model: {e}")
                    self.siamese_trainer = None
            else:
                print("⚠️  Siamese model not found")
                self.siamese_trainer = None
            
            # Try to load Prototypical network
            proto_path = MODELS_DIR / 'prototypical_encoder.h5'
            if proto_path.exists():
                try:
                    temp_model = models.load_model(str(proto_path), compile=False)
                    input_shape = temp_model.input.shape[1:]
                    self.proto_net = PrototypicalNetwork(input_shape=input_shape)
                    self.proto_net.load()
                    print("✓ Loaded Prototypical network")
                except Exception as e:
                    print(f"⚠️  Could not load Prototypical network: {e}")
                    self.proto_net = None
            else:
                print("⚠️  Prototypical network not found")
                self.proto_net = None
                
        except Exception as e:
            print(f"⚠️  Error initializing adaptive models: {e}")
            self.siamese_trainer = None
            self.proto_net = None
    
    def detect_new_generator(self, sample, threshold=0.5):
        """
        Detect if a sample comes from a potentially new generator.
        
        Args:
            sample: Preprocessed audio sample
            threshold: Distance threshold for detection
        
        Returns:
            (is_new, distance) tuple
        """
        if self.siamese_trainer is None:
            return False, 1.0
        
        if self.siamese_trainer.reference_embeddings.get('real') is None:
            return False, 1.0
        
        try:
            # Get embedding
            embedding = self.siamese_trainer.embedding_network.predict(sample, verbose=0)[0]
            
            # Compute distances
            dist_real = float(np.linalg.norm(embedding - self.siamese_trainer.reference_embeddings['real']))
            dist_fake = float(np.linalg.norm(embedding - self.siamese_trainer.reference_embeddings['fake']))
            
            min_dist = min(dist_real, dist_fake)
            is_new = bool(min_dist > threshold)
            
            return is_new, float(min_dist)
            
        except Exception as e:
            print(f"[AdaptiveSystem] Error in detect_new_generator: {e}")
            return False, 1.0
    
    def adapt_one_shot(self, sample, label, generator_name=None):
        """
        Perform one-shot adaptation with a single sample.
        
        Args:
            sample: Preprocessed audio sample
            label: 0 for real, 1 for fake
            generator_name: Optional name for the generator
        
        Returns:
            (success, message) tuple
        """
        try:
            if generator_name is None:
                generator_name = f"generator_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Update Siamese embeddings
            if self.siamese_trainer is not None:
                try:
                    embedding = self.siamese_trainer.embedding_network.predict(sample, verbose=0)[0]
                    
                    label_key = 'real' if label == 0 else 'fake'
                    
                    if self.siamese_trainer.reference_embeddings.get(label_key) is not None:
                        momentum = 0.9
                        self.siamese_trainer.reference_embeddings[label_key] = (
                            momentum * self.siamese_trainer.reference_embeddings[label_key] +
                            (1 - momentum) * embedding
                        )
                    else:
                        self.siamese_trainer.reference_embeddings[label_key] = embedding
                    
                    self.siamese_trainer.save_models()
                except Exception as e:
                    print(f"[AdaptiveSystem] Siamese adaptation error: {e}")
            
            # Update Prototypical network
            if self.proto_net is not None:
                try:
                    self.proto_net.update_prototype(sample, label, momentum=0.9)
                    self.proto_net.save()
                except Exception as e:
                    print(f"[AdaptiveSystem] Prototypical adaptation error: {e}")
            
            # Track adaptation
            self.known_generators[generator_name] = {
                'samples': 1,
                'last_update': datetime.now().isoformat(),
                'label': int(label)
            }
            
            self.adaptation_history.append({
                'timestamp': datetime.now().isoformat(),
                'generator': generator_name,
                'label': int(label),
                'type': 'one_shot'
            })
            
            return True, f"Successfully adapted to {generator_name}"
            
        except Exception as e:
            return False, f"Adaptation failed: {str(e)}"
    
    def ensemble_predict(self, sample):
        """
        Ensemble prediction combining Siamese and Prototypical networks.
        
        Args:
            sample: Preprocessed audio sample
        
        Returns:
            (prediction, confidence) tuple
        """
        predictions = []
        confidences = []
        
        # Siamese prediction
        if self.siamese_trainer is not None:
            try:
                pred_siamese, conf_siamese = self.siamese_trainer.predict_one_shot(sample)
                predictions.append(1 if pred_siamese == 'Fake' else 0)
                confidences.append(float(conf_siamese))
            except Exception as e:
                print(f"[AdaptiveSystem] Siamese prediction error: {e}")
        
        # Prototypical prediction
        if self.proto_net is not None:
            try:
                pred_proto, conf_proto, _ = self.proto_net.predict(sample)
                predictions.append(int(pred_proto))
                confidences.append(float(conf_proto))
            except Exception as e:
                print(f"[AdaptiveSystem] Prototypical prediction error: {e}")
        
        if not predictions:
            return None, 0.0
        
        # Weighted average
        total_conf = sum(confidences)
        if total_conf > 0:
            weights = np.array(confidences) / total_conf
            final_pred = float(np.average(predictions, weights=weights))
        else:
            final_pred = np.mean(predictions)
        
        final_conf = float(np.mean(confidences))
        
        label = 'Fake' if final_pred > 0.5 else 'Real'
        
        return label, final_conf
    
    def get_adaptation_status(self):
        """
        Get current adaptation status and history.
        
        Returns:
            dict with status information
        """
        status = {
            'known_generators': convert_to_serializable(self.known_generators),
            'adaptation_history': convert_to_serializable(self.adaptation_history[-10:]),
            'total_adaptations': len(self.adaptation_history),
            'siamese_available': self.siamese_trainer is not None,
            'prototypical_available': self.proto_net is not None
        }
        return status
    
    def save_state(self, path=None):
        """Save complete adaptation state."""
        if path is None:
            path = MODELS_DIR
        
        path = Path(path)
        path.mkdir(exist_ok=True)
        
        state = {
            'known_generators': convert_to_serializable(self.known_generators),
            'adaptation_history': convert_to_serializable(self.adaptation_history),
            'confidence_threshold': float(self.confidence_threshold),
            'adaptation_threshold': float(self.adaptation_threshold)
        }
        
        state_file = path / 'adaptation_state.json'
        
        try:
            with open(state_file, 'w') as f:
                json.dump(state, f, indent=2)
            print(f"[AdaptiveSystem] ✓ Saved state to {state_file}")
        except Exception as e:
            print(f"[AdaptiveSystem] ✗ Failed to save state: {e}")
    
    def load_state(self, path=None):
        """Load complete adaptation state."""
        if path is None:
            path = MODELS_DIR
        
        path = Path(path)
        state_file = path / 'adaptation_state.json'
        
        try:
            if state_file.exists():
                with open(state_file, 'r') as f:
                    state = json.load(f)
                
                self.known_generators = state.get('known_generators', {})
                self.adaptation_history = state.get('adaptation_history', [])
                self.confidence_threshold = state.get('confidence_threshold', 0.7)
                self.adaptation_threshold = state.get('adaptation_threshold', 0.5)
                
                print(f"[AdaptiveSystem] ✓ Loaded state from {state_file}")
                return True
        except Exception as e:
            print(f"[AdaptiveSystem] Failed to load state: {e}")
        
        return False
    
    def reset(self):
        """Reset adaptation history and reinitialize."""
        self.known_generators = {
            'real': {'samples': 0, 'last_update': None},
            'fake_standard': {'samples': 0, 'last_update': None}
        }
        self.adaptation_history = []
        print("[AdaptiveSystem] Reset complete")