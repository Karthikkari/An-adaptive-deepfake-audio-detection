# training/train_cnn_bilstm.py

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

def create_cnn_bilstm_model(input_shape=None, num_classes=2, embedding_dim=128):
    """CNN + BiLSTM Model (Final Model)"""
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
    
    x = layers.Conv2D(256, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    
    # Reshape for BiLSTM
    shape = x.shape
    x = layers.Reshape((shape[1], shape[2] * shape[3]))(x)
    
    # BiLSTM
    x = layers.Bidirectional(layers.LSTM(128, return_sequences=True))(x)
    x = layers.Dropout(0.4)(x)
    x = layers.Bidirectional(layers.LSTM(64))(x)
    x = layers.Dropout(0.4)(x)
    
    # Dense
    x = layers.Dense(256, activation='relu')(x)
    x = layers.Dropout(0.3)(x)
    embedding = layers.Dense(embedding_dim, activation='relu', name='embedding')(x)
    outputs = layers.Dense(num_classes, activation='softmax', name='output')(embedding)
    
    model = models.Model(inputs=inputs, outputs=outputs)
    return model


def create_embedding_model(full_model):
    """Create embedding extractor."""
    embedding_layer = full_model.get_layer('embedding')
    return models.Model(inputs=full_model.input, outputs=embedding_layer.output)


def compile_model(model, learning_rate=0.001):
    model.compile(
        optimizer=Adam(learning_rate=learning_rate),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    return model


def get_callbacks(model_name='cnn_bilstm_model'):
    return [
        callbacks.EarlyStopping(
            monitor='val_loss',
            patience=15,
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


def train_cnn_bilstm(X_train, y_train, X_val, y_val, epochs=50, batch_size=32):
    """Train the CNN-BiLSTM model."""
    y_train = np.array(y_train).flatten().astype(np.int32)
    y_val = np.array(y_val).flatten().astype(np.int32)
    
    print(f"\n[CNN-BiLSTM] Training data: {X_train.shape}, Labels: {y_train.shape}")
    print(f"[CNN-BiLSTM] Validation data: {X_val.shape}, Labels: {y_val.shape}")
    
    input_shape = X_train.shape[1:]
    model = create_cnn_bilstm_model(input_shape=input_shape)
    model = compile_model(model)
    
    print("\nCNN-BiLSTM Model Summary:")
    model.summary()
    
    print(f"\nStarting CNN-BiLSTM training for {epochs} epochs...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs,
        batch_size=batch_size,
        callbacks=get_callbacks('cnn_bilstm_model'),
        verbose=1
    )
    
    return model, history


def evaluate_model(model, X_test, y_test):
    """Evaluate model."""
    from sklearn.metrics import classification_report, confusion_matrix
    
    y_test = np.array(y_test).flatten().astype(np.int32)
    
    y_pred_prob = model.predict(X_test)
    y_pred = np.argmax(y_pred_prob, axis=1)
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Real', 'Fake']))
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    results = model.evaluate(X_test, y_test, verbose=1)
    return results