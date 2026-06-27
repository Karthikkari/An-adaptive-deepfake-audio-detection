# training/train_cnn.py

import tensorflow as tf
from tensorflow.keras import layers, models, callbacks
from tensorflow.keras.optimizers import Adam
import numpy as np
import os
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from config import MODEL_CONFIG, MODELS_DIR

# Create models directory
os.makedirs(MODELS_DIR, exist_ok=True)

def create_cnn_model(input_shape=None, num_classes=2):
    """CNN Baseline Model for Deepfake Audio Detection"""
    if input_shape is None:
        input_shape = MODEL_CONFIG['input_shape']
    
    model = models.Sequential([
        layers.Input(shape=input_shape),
        
        # Block 1
        layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        # Block 2
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        # Block 3
        layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        # Block 4
        layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        
        # Classifier
        layers.Dropout(0.5),
        layers.Flatten(),
        layers.Dense(256, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(128, activation='relu'),
        layers.Dense(num_classes, activation='softmax')
    ])
    
    return model


def compile_model(model, learning_rate=0.001):
    """Compile with simple metrics that work."""
    model.compile(
        optimizer=Adam(learning_rate=learning_rate),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    return model


def get_callbacks(model_name='cnn_model'):
    """Training callbacks."""
    return [
        callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7,
            verbose=1
        ),
        callbacks.ModelCheckpoint(
            str(MODELS_DIR / f'{model_name}.h5'),
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1
        )
    ]


def train_cnn(X_train, y_train, X_val, y_val, epochs=50, batch_size=32):
    """Train the CNN model."""
    # Ensure labels are correct shape
    y_train = np.array(y_train).flatten().astype(np.int32)
    y_val = np.array(y_val).flatten().astype(np.int32)
    
    print(f"\n[CNN] Training data: {X_train.shape}, Labels: {y_train.shape}")
    print(f"[CNN] Validation data: {X_val.shape}, Labels: {y_val.shape}")
    
    # Create model
    input_shape = X_train.shape[1:]
    model = create_cnn_model(input_shape=input_shape)
    model = compile_model(model)
    
    print("\nCNN Model Summary:")
    model.summary()
    
    # Train
    print(f"\nStarting CNN training for {epochs} epochs...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs,
        batch_size=batch_size,
        callbacks=get_callbacks('cnn_model'),
        verbose=1
    )
    
    return model, history