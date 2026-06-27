#!/usr/bin/env python3
"""
Train only the One-Shot Learning models (Siamese and Prototypical Networks)
Use this after CNN models are already trained.
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

import numpy as np
from sklearn.model_selection import train_test_split

from training.data_loader import DeepfakeDataLoader
from oneshot_learning.siamese_model import SiameseTrainer
from oneshot_learning.prototypical_network import PrototypicalNetwork

def ensure_labels_shape(y):
    """Ensure labels are 1D array."""
    if len(y.shape) > 1:
        y = y.squeeze()
    return y.astype(np.int32)

def train_oneshot_models():
    """Train only Siamese and Prototypical networks."""
    
    print("="*60)
    print("ONE-SHOT LEARNING MODELS TRAINING")
    print("="*60)
    
    # Step 1: Load Data
    print("\n[Step 1/3] Loading data...")
    loader = DeepfakeDataLoader()
    
    (X_train, y_train), (X_val, y_val), (X_test, y_test) = loader.prepare_data(
        max_samples=500
    )
    
    # Ensure correct label shapes
    y_train = ensure_labels_shape(y_train)
    y_val = ensure_labels_shape(y_val)
    y_test = ensure_labels_shape(y_test)
    
    print(f"✓ Data loaded:")
    print(f"  Training: {X_train.shape}, Labels: {y_train.shape}")
    print(f"  Input shape for models: {X_train.shape[1:]}")
    
    # Get the actual input shape from data
    input_shape = X_train.shape[1:]  # (128, 94, 1)
    
    # Step 2: Train Siamese Network
    print("\n[Step 2/3] Training Siamese Network for One-Shot Learning...")
    
    siamese_trainer = SiameseTrainer(input_shape=input_shape)
    siamese_trainer.train(X_train, y_train, epochs=20, num_pairs=3000)
    
    # Store reference embeddings
    X_real = X_train[y_train == 0][:100]
    X_fake = X_train[y_train == 1][:100]
    
    siamese_trainer.store_reference_embeddings(X_real, X_fake)
    siamese_trainer.save_models()
    
    print("✓ Siamese Network trained and saved")
    
    # Step 3: Train Prototypical Network
    print("\n[Step 3/3] Training Prototypical Network...")
    
    proto_net = PrototypicalNetwork(input_shape=input_shape)
    proto_net.train_encoder(X_train, y_train, epochs=15)
    proto_net.compute_prototypes(X_train[:200], y_train[:200])
    proto_net.save()
    
    print("✓ Prototypical Network trained and saved")
    
    # Final Summary
    print("\n" + "="*60)
    print("ONE-SHOT LEARNING TRAINING COMPLETE!")
    print("="*60)
    print(f"\nModels saved to: models/")
    print(f"  - siamese_model.h5")
    print(f"  - embedding_network.h5")
    print(f"  - prototypical_encoder.h5")
    print(f"  - reference_embeddings.npy")
    print(f"  - prototypes.npy")
    print(f"\nYou can now run the backend server:")
    print(f"  python main.py")
    print("="*60)

if __name__ == "__main__":
    train_oneshot_models()