# training/train_cnn_lstm.py

import tensorflow as tf
from tensorflow.keras import layers, models, callbacks
from tensorflow.keras.optimizers import Adam
import numpy as np
import os
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from config import MODEL_CONFIG, MODELS_DIR

os.makedirs(MODELS_DIR, exist_ok=True)

def create_cnn_lstm_model(input_shape=None, num_classes=2):
    """CNN + LSTM Model"""
    if input_shape is None:
        input_shape = MODEL_CONFIG['input_shape']
    
    inputs = layers.Input(shape=input_shape)
    
    # CNN
    x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(inputs)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    
    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    
    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    
    # Reshape for LSTM
    shape = x.shape
    x = layers.Reshape((shape[1], shape[2] * shape[3]))(x)
    
    # LSTM
    x = layers.LSTM(128, return_sequences=True)(x)
    x = layers.Dropout(0.3)(x)
    x = layers.LSTM(64)(x)
    x = layers.Dropout(0.3)(x)
    
    # Dense
    x = layers.Dense(128, activation='relu')(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(num_classes, activation='softmax')(x)
    
    model = models.Model(inputs=inputs, outputs=outputs)
    return model


def compile_model(model, learning_rate=0.001):
    model.compile(
        optimizer=Adam(learning_rate=learning_rate),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    return model


def get_callbacks(model_name='cnn_lstm_model'):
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


def train_cnn_lstm(X_train, y_train, X_val, y_val, epochs=50, batch_size=32):
    """Train the CNN-LSTM model."""
    y_train = np.array(y_train).flatten().astype(np.int32)
    y_val = np.array(y_val).flatten().astype(np.int32)
    
    print(f"\n[CNN-LSTM] Training data: {X_train.shape}, Labels: {y_train.shape}")
    print(f"[CNN-LSTM] Validation data: {X_val.shape}, Labels: {y_val.shape}")
    
    input_shape = X_train.shape[1:]
    model = create_cnn_lstm_model(input_shape=input_shape)
    model = compile_model(model)
    
    print("\nCNN-LSTM Model Summary:")
    model.summary()
    
    print(f"\nStarting CNN-LSTM training for {epochs} epochs...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs,
        batch_size=batch_size,
        callbacks=get_callbacks('cnn_lstm_model'),
        verbose=1
    )
    
    return model, history