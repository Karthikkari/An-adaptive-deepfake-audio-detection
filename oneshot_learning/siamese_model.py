# oneshot_learning/siamese_model.py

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


def create_embedding_network(input_shape):
    """Create the embedding network (shared weights in Siamese)."""
    
    inputs = layers.Input(shape=input_shape)
    
    # CNN Feature Extraction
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
    x = layers.GlobalAveragePooling2D()(x)
    
    # Dense embedding
    x = layers.Dense(256, activation='relu')(x)
    x = layers.Dropout(0.3)(x)
    embedding = layers.Dense(128, activation=None, name='embedding_output')(x)
    
    # L2 normalize embedding
    embedding = layers.Lambda(lambda t: tf.math.l2_normalize(t, axis=1))(embedding)
    
    model = models.Model(inputs=inputs, outputs=embedding, name='embedding_network')
    
    return model


def create_siamese_network(input_shape):
    """Create Siamese Network for one-shot learning."""
    
    # Create shared embedding network
    embedding_network = create_embedding_network(input_shape)
    
    # Two inputs
    input_a = layers.Input(shape=input_shape, name='input_a')
    input_b = layers.Input(shape=input_shape, name='input_b')
    
    # Get embeddings (shared weights)
    embedding_a = embedding_network(input_a)
    embedding_b = embedding_network(input_b)
    
    # Compute L1 distance
    L1_distance = layers.Lambda(
        lambda tensors: tf.abs(tensors[0] - tensors[1]),
        name='L1_distance'
    )([embedding_a, embedding_b])
    
    # Dense layer for similarity
    x = layers.Dense(64, activation='relu')(L1_distance)
    x = layers.Dropout(0.3)(x)
    
    # Output: similarity score (0 = different, 1 = similar)
    similarity = layers.Dense(1, activation='sigmoid', name='similarity')(x)
    
    model = models.Model(
        inputs=[input_a, input_b],
        outputs=similarity,
        name='siamese_network'
    )
    
    return model, embedding_network


class SiameseTrainer:
    """Trainer for Siamese Network."""
    
    def __init__(self, input_shape=None, learning_rate=0.0001):
        # Use provided input_shape or default
        if input_shape is None:
            input_shape = MODEL_CONFIG['input_shape']
        
        self.input_shape = input_shape
        self.learning_rate = learning_rate
        
        print(f"[Siamese] Using input shape: {self.input_shape}")
        
        self.siamese_model, self.embedding_network = create_siamese_network(self.input_shape)
        self._compile_model()
        
        # Store reference embeddings
        self.reference_embeddings = {
            'real': None,
            'fake': None
        }
    
    def _compile_model(self):
        """Compile the Siamese model."""
        self.siamese_model.compile(
            optimizer=Adam(learning_rate=self.learning_rate),
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
    
    def create_pairs(self, X, y, num_pairs=1000):
        """Create positive and negative pairs for training."""
        pairs_a = []
        pairs_b = []
        labels = []
        
        # Ensure y is 1D
        y = np.array(y).flatten()
        
        # Group samples by class
        class_indices = {0: [], 1: []}
        for idx, label in enumerate(y):
            class_indices[int(label)].append(idx)
        
        print(f"  Class 0 (Real): {len(class_indices[0])} samples")
        print(f"  Class 1 (Fake): {len(class_indices[1])} samples")
        
        for _ in range(num_pairs):
            # 50% positive pairs (same class)
            if np.random.random() < 0.5:
                label = np.random.choice([0, 1])
                if len(class_indices[label]) >= 2:
                    idx1, idx2 = np.random.choice(class_indices[label], 2, replace=False)
                    pairs_a.append(X[idx1])
                    pairs_b.append(X[idx2])
                    labels.append(1)  # Similar
            # 50% negative pairs (different class)
            else:
                if class_indices[0] and class_indices[1]:
                    idx1 = np.random.choice(class_indices[0])
                    idx2 = np.random.choice(class_indices[1])
                    pairs_a.append(X[idx1])
                    pairs_b.append(X[idx2])
                    labels.append(0)  # Different
        
        pairs_a = np.array(pairs_a)
        pairs_b = np.array(pairs_b)
        labels = np.array(labels).astype(np.float32)
        
        return [pairs_a, pairs_b], labels
    
    def train(self, X, y, epochs=20, batch_size=32, num_pairs=5000):
        """Train the Siamese network."""
        print(f"\n[Siamese] Input data shape: {X.shape}")
        print(f"[Siamese] Creating {num_pairs} training pairs...")
        
        [pairs_a, pairs_b], pair_labels = self.create_pairs(X, y, num_pairs)
        
        print(f"  Pairs shape: {pairs_a.shape}")
        print(f"  Labels shape: {pair_labels.shape}")
        
        # Validation split
        split_idx = int(0.8 * len(pair_labels))
        train_pairs = [pairs_a[:split_idx], pairs_b[:split_idx]]
        train_labels = pair_labels[:split_idx]
        val_pairs = [pairs_a[split_idx:], pairs_b[split_idx:]]
        val_labels = pair_labels[split_idx:]
        
        print(f"  Training pairs: {len(train_labels)}, Validation pairs: {len(val_labels)}")
        
        # Callbacks
        training_callbacks = [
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
                verbose=1
            )
        ]
        
        print(f"\n[Siamese] Starting training for {epochs} epochs...")
        
        history = self.siamese_model.fit(
            train_pairs,
            train_labels,
            validation_data=(val_pairs, val_labels),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=training_callbacks,
            verbose=1
        )
        
        return history
    
    def store_reference_embeddings(self, X_real, X_fake):
        """Store reference embeddings for each class."""
        print("\n[Siamese] Computing reference embeddings...")
        
        # Get embeddings
        real_embeddings = self.embedding_network.predict(X_real, verbose=0)
        fake_embeddings = self.embedding_network.predict(X_fake, verbose=0)
        
        # Store mean embeddings (prototypes)
        self.reference_embeddings['real'] = np.mean(real_embeddings, axis=0)
        self.reference_embeddings['fake'] = np.mean(fake_embeddings, axis=0)
        
        print(f"  Real embedding shape: {self.reference_embeddings['real'].shape}")
        print(f"  Fake embedding shape: {self.reference_embeddings['fake'].shape}")
    
    def predict_one_shot(self, sample, k=5):
        """Predict using one-shot comparison."""
        # Get sample embedding
        sample_embedding = self.embedding_network.predict(sample, verbose=0)
        
        # Compute distances to reference embeddings
        dist_real = np.linalg.norm(sample_embedding - self.reference_embeddings['real'])
        dist_fake = np.linalg.norm(sample_embedding - self.reference_embeddings['fake'])
        
        # Convert to similarity
        sim_real = 1 / (1 + dist_real)
        sim_fake = 1 / (1 + dist_fake)
        
        # Normalize
        total = sim_real + sim_fake
        conf_real = sim_real / total
        conf_fake = sim_fake / total
        
        if conf_fake > conf_real:
            return 'Fake', float(conf_fake)
        else:
            return 'Real', float(conf_real)
    
    def save_models(self, path=None):
        """Save Siamese and embedding models."""
        if path is None:
            path = MODELS_DIR
        
        path = Path(path)
        path.mkdir(exist_ok=True)
        
        self.siamese_model.save(str(path / 'siamese_model.h5'))
        self.embedding_network.save(str(path / 'embedding_network.h5'))
        
        # Save reference embeddings
        np.save(str(path / 'reference_embeddings.npy'), self.reference_embeddings)
        print(f"[Siamese] Models saved to {path}")
    
    def load_models(self, path=None):
        """Load saved models."""
        if path is None:
            path = MODELS_DIR
        
        path = Path(path)
        
        self.siamese_model = models.load_model(str(path / 'siamese_model.h5'))
        self.embedding_network = models.load_model(str(path / 'embedding_network.h5'))
        self.reference_embeddings = np.load(
            str(path / 'reference_embeddings.npy'), 
            allow_pickle=True
        ).item()
        print(f"[Siamese] Models loaded from {path}")


if __name__ == "__main__":
    from training.data_loader import SyntheticDataGenerator
    from sklearn.model_selection import train_test_split
    
    # Generate data
    print("Generating synthetic data...")
    generator = SyntheticDataGenerator(num_samples=1000)
    X, y = generator.generate_dataset()
    
    y = y.flatten().astype(np.int32)
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Data shape: {X_train.shape}")
    print(f"Input shape for model: {X_train.shape[1:]}")
    
    # Create trainer with correct input shape
    trainer = SiameseTrainer(input_shape=X_train.shape[1:])
    
    # Train
    print("\nTraining Siamese Network...")
    trainer.train(X_train, y_train, epochs=10, num_pairs=2000)
    
    # Store reference embeddings
    X_real = X_train[y_train == 0][:50]
    X_fake = X_train[y_train == 1][:50]
    trainer.store_reference_embeddings(X_real, X_fake)
    
    # Test one-shot prediction
    print("\nTesting one-shot predictions...")
    correct = 0
    for i in range(len(X_test)):
        sample = X_test[i:i+1]
        pred, conf = trainer.predict_one_shot(sample)
        true_label = 'Fake' if y_test[i] == 1 else 'Real'
        if pred == true_label:
            correct += 1
    
    print(f"One-shot accuracy: {correct/len(X_test)*100:.2f}%")
    
    # Save models
    trainer.save_models()