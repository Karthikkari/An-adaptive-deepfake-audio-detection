#!/usr/bin/env python3
"""
Complete training pipeline for Adaptive Deepfake Detection System
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

import numpy as np
from sklearn.model_selection import train_test_split
import argparse

from training.data_loader import DeepfakeDataLoader, SyntheticDataGenerator
from training.train_cnn import train_cnn
from training.train_cnn_lstm import train_cnn_lstm
from training.train_cnn_bilstm import train_cnn_bilstm
from oneshot_learning.siamese_model import SiameseTrainer
from oneshot_learning.prototypical_network import PrototypicalNetwork

def ensure_labels_shape(y):
    """Ensure labels are 1D array."""
    if len(y.shape) > 1:
        y = y.squeeze()
    return y.astype(np.int32)

def train_all_models(use_synthetic=False, epochs=30):
    """Train all models in the pipeline."""
    
    print("="*60)
    print("ADAPTIVE DEEPFAKE AUDIO DETECTION - TRAINING PIPELINE")
    print("="*60)
    
    # Step 1: Load Data
    print("\n[Step 1/6] Loading data...")
    
    if use_synthetic:
        print("Using synthetic data for testing...")
        generator = SyntheticDataGenerator(num_samples=2000)
        X, y = generator.generate_dataset()
        
        # Ensure correct label shape
        y = ensure_labels_shape(y)
        
        # Split data
        X_train, X_temp, y_train, y_temp = train_test_split(
            X, y, test_size=0.3, random_state=42, stratify=y
        )
        X_val, X_test, y_val, y_test = train_test_split(
            X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp
        )
        
    else:
        print("Loading real datasets...")
        loader = DeepfakeDataLoader()
        try:
            (X_train, y_train), (X_val, y_val), (X_test, y_test) = loader.prepare_data(
                max_samples=500
            )
            
            # Ensure correct label shapes
            y_train = ensure_labels_shape(y_train)
            y_val = ensure_labels_shape(y_val)
            y_test = ensure_labels_shape(y_test)
            
        except Exception as e:
            print(f"Error loading real data: {e}")
            print("Falling back to synthetic data...")
            generator = SyntheticDataGenerator(num_samples=2000)
            X, y = generator.generate_dataset()
            y = ensure_labels_shape(y)
            
            X_train, X_temp, y_train, y_temp = train_test_split(
                X, y, test_size=0.3, random_state=42, stratify=y
            )
            X_val, X_test, y_val, y_test = train_test_split(
                X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp
            )
    
    print(f"✓ Data loaded:")
    print(f"  Training: {X_train.shape}, Labels: {y_train.shape}")
    print(f"  Validation: {X_val.shape}, Labels: {y_val.shape}")
    print(f"  Test: {X_test.shape}, Labels: {y_test.shape}")
    
    # Verify label shapes
    assert len(y_train.shape) == 1, f"y_train should be 1D, got {y_train.shape}"
    assert len(y_val.shape) == 1, f"y_val should be 1D, got {y_val.shape}"
    assert len(y_test.shape) == 1, f"y_test should be 1D, got {y_test.shape}"
    
    # Step 2: Train CNN Model
    print("\n[Step 2/6] Training CNN Model (Baseline)...")
    cnn_model, cnn_history = train_cnn(
        X_train, y_train, X_val, y_val, 
        epochs=epochs, batch_size=32
    )
    
    # Evaluate
    cnn_results = cnn_model.evaluate(X_test, y_test, verbose=0)
    print(f"✓ CNN Test Accuracy: {cnn_results[1]*100:.2f}%")
    
    # Step 3: Train CNN-LSTM Model
    print("\n[Step 3/6] Training CNN-LSTM Model...")
    cnn_lstm_model, cnn_lstm_history = train_cnn_lstm(
        X_train, y_train, X_val, y_val,
        epochs=epochs, batch_size=32
    )
    
    cnn_lstm_results = cnn_lstm_model.evaluate(X_test, y_test, verbose=0)
    print(f"✓ CNN-LSTM Test Accuracy: {cnn_lstm_results[1]*100:.2f}%")
    
    # Step 4: Train CNN-BiLSTM Model (Final Model)
    print("\n[Step 4/6] Training CNN-BiLSTM Model (Final)...")
    cnn_bilstm_model, cnn_bilstm_history = train_cnn_bilstm(
        X_train, y_train, X_val, y_val,
        epochs=epochs, batch_size=32
    )
    
    cnn_bilstm_results = cnn_bilstm_model.evaluate(X_test, y_test, verbose=0)
    print(f"✓ CNN-BiLSTM Test Accuracy: {cnn_bilstm_results[1]*100:.2f}%")
    
    # Step 5: Train Siamese Network
    print("\n[Step 5/6] Training Siamese Network for One-Shot Learning...")
    siamese_trainer = SiameseTrainer()
    
    # Remove channel dimension for Siamese network
    X_train_siamese = X_train.squeeze(-1) if X_train.shape[-1] == 1 else X_train
    
    siamese_trainer.train(X_train_siamese, y_train, epochs=20, num_pairs=3000)
    
    # Store reference embeddings
    X_real = X_train_siamese[y_train == 0][:100]
    X_fake = X_train_siamese[y_train == 1][:100]
    
    # Add channel dimension back
    if len(X_real.shape) == 3:
        X_real = np.expand_dims(X_real, axis=-1)
        X_fake = np.expand_dims(X_fake, axis=-1)
    
    siamese_trainer.store_reference_embeddings(X_real, X_fake)
    siamese_trainer.save_models()
    
    print("✓ Siamese Network trained and saved")
    
    # Step 6: Train Prototypical Network
    print("\n[Step 6/6] Training Prototypical Network...")
    proto_net = PrototypicalNetwork()
    
    # Remove channel dimension
    X_train_proto = X_train.squeeze(-1) if X_train.shape[-1] == 1 else X_train
    
    proto_net.train_encoder(X_train_proto, y_train, epochs=15)
    proto_net.compute_prototypes(X_train_proto[:200], y_train[:200])
    proto_net.save()
    
    print("✓ Prototypical Network trained and saved")
    
    # Final Summary
    print("\n" + "="*60)
    print("TRAINING COMPLETE!")
    print("="*60)
    print(f"\nModel Performance Summary:")
    print(f"  CNN:         {cnn_results[1]*100:.2f}%")
    print(f"  CNN-LSTM:    {cnn_lstm_results[1]*100:.2f}%")
    print(f"  CNN-BiLSTM:  {cnn_bilstm_results[1]*100:.2f}% ⭐ (Best)")
    print(f"\nAll models saved to: models/")
    print(f"\nYou can now run the backend server:")
    print(f"  python main.py")
    print("="*60)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Train Deepfake Detection Models')
    parser.add_argument('--synthetic', action='store_true', 
                        help='Use synthetic data instead of real datasets')
    parser.add_argument('--epochs', type=int, default=30,
                        help='Number of training epochs (default: 30)')
    
    args = parser.parse_args()
    
    train_all_models(use_synthetic=args.synthetic, epochs=args.epochs)