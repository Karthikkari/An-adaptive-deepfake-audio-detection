# oneshot_learning/prototypical_network.py

import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.optimizers import Adam
import numpy as np
import os
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from config import MODEL_CONFIG, MODELS_DIR

os.makedirs(MODELS_DIR, exist_ok=True)


class PrototypicalNetwork:
    """Prototypical Network for few-shot learning."""
    
    def __init__(self, input_shape=None, embedding_dim=128):
        if input_shape is None:
            input_shape = MODEL_CONFIG['input_shape']
        
        self.input_shape = input_shape
        self.embedding_dim = embedding_dim
        
        print(f"[Prototypical] Using input shape: {self.input_shape}")
        
        self.encoder = self._build_encoder()
        self.prototypes = {}
        
    def _build_encoder(self):
        """Build the feature encoder network."""
        inputs = layers.Input(shape=self.input_shape)
        
        # CNN layers
        x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(inputs)
        x = layers.BatchNormalization()(x)
        x = layers.MaxPooling2D((2, 2))(x)
        
        x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(inputs)
        x = layers.BatchNormalization()(x)
        x = layers.MaxPooling2D((2, 2))(x)
        
        x = layers.Conv2D(256, (3, 3), activation='relu', padding='same')(x)
        x = layers.BatchNormalization()(x)
        x = layers.MaxPooling2D((2, 2))(x)
        
        x = layers.Conv2D(512, (3, 3), activation='relu', padding='same')(x)
        x = layers.BatchNormalization()(x)
        x = layers.GlobalAveragePooling2D()(x)
        
        # Embedding
        x = layers.Dense(256, activation='relu')(x)
        embedding = layers.Dense(self.embedding_dim, activation=None)(x)
        
        model = models.Model(inputs=inputs, outputs=embedding, name='prototypical_encoder')
        
        return model
    
    def compute_prototypes(self, support_set, support_labels):
        """Compute class prototypes from support set."""
        support_labels = np.array(support_labels).flatten()
        
        embeddings = self.encoder.predict(support_set, verbose=0)
        unique_labels = np.unique(support_labels)
        
        print(f"[Prototypical] Computing prototypes for {len(unique_labels)} classes...")
        
        for label in unique_labels:
            class_mask = support_labels == label
            class_embeddings = embeddings[class_mask]
            prototype = np.mean(class_embeddings, axis=0)
            self.prototypes[int(label)] = prototype
            print(f"  Class {label}: {sum(class_mask)} samples -> prototype shape {prototype.shape}")
        
        return self.prototypes
    
    def euclidean_distance(self, query_embedding, prototype):
        """Compute Euclidean distance."""
        return np.sqrt(np.sum((query_embedding - prototype) ** 2))
    
    def predict(self, query_sample):
        """Predict class based on nearest prototype."""
        query_embedding = self.encoder.predict(query_sample, verbose=0)[0]
        
        distances = {}
        for label, prototype in self.prototypes.items():
            distances[label] = self.euclidean_distance(query_embedding, prototype)
        
        # Predict nearest class
        predicted_label = min(distances, key=distances.get)
        
        # Compute confidence using softmax over negative distances
        neg_distances = np.array([-distances[label] for label in sorted(distances.keys())])
        exp_distances = np.exp(neg_distances - np.max(neg_distances))
        probs = exp_distances / np.sum(exp_distances)
        
        confidence = probs[predicted_label]
        
        return predicted_label, confidence, distances
    
    def adapt_to_new_class(self, support_samples, new_label):
        """Adapt to a new class with few samples."""
        embeddings = self.encoder.predict(support_samples, verbose=0)
        prototype = np.mean(embeddings, axis=0)
        self.prototypes[new_label] = prototype
        
        print(f"[Prototypical] Added prototype for class {new_label} ({len(support_samples)} samples)")
        return prototype
    
    def update_prototype(self, new_samples, label, momentum=0.9):
        """Update existing prototype."""
        if label not in self.prototypes:
            self.adapt_to_new_class(new_samples, label)
            return
        
        new_embeddings = self.encoder.predict(new_samples, verbose=0)
        new_prototype = np.mean(new_embeddings, axis=0)
        
        self.prototypes[label] = (
            momentum * self.prototypes[label] + 
            (1 - momentum) * new_prototype
        )
        print(f"[Prototypical] Updated prototype for class {label}")
    
    def train_encoder(self, X, y, epochs=30, batch_size=32):
        """Train encoder using classification objective."""
        y = np.array(y).flatten().astype(np.int32)
        
        print(f"\n[Prototypical] Training encoder...")
        print(f"  Input shape: {X.shape}")
        print(f"  Labels shape: {y.shape}")
        
        # Build a classification model on top of encoder
        inputs = layers.Input(shape=self.input_shape)
        embeddings = self.encoder(inputs)
        outputs = layers.Dense(2, activation='softmax')(embeddings)
        
        classifier = models.Model(inputs=inputs, outputs=outputs)
        classifier.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        # Train
        classifier.fit(
            X, y,
            epochs=epochs,
            batch_size=batch_size,
            validation_split=0.2,
            verbose=1,
            callbacks=[
                tf.keras.callbacks.EarlyStopping(
                    monitor='val_loss',
                    patience=5,
                    restore_best_weights=True
                )
            ]
        )
        
        print("[Prototypical] Encoder training complete")
    
    def save(self, path=None):
        """Save model and prototypes."""
        if path is None:
            path = MODELS_DIR
        
        path = Path(path)
        path.mkdir(exist_ok=True)
        
        self.encoder.save(str(path / 'prototypical_encoder.h5'))
        np.save(str(path / 'prototypes.npy'), self.prototypes)
        print(f"[Prototypical] Saved to {path}")
    
    def load(self, path=None):
        """Load model and prototypes."""
        if path is None:
            path = MODELS_DIR
        
        path = Path(path)
        
        self.encoder = models.load_model(str(path / 'prototypical_encoder.h5'))
        self.prototypes = np.load(str(path / 'prototypes.npy'), allow_pickle=True).item()
        print(f"[Prototypical] Loaded from {path}")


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
    
    # Create and train
    proto_net = PrototypicalNetwork(input_shape=X_train.shape[1:])
    proto_net.train_encoder(X_train, y_train, epochs=10)
    
    # Compute prototypes
    proto_net.compute_prototypes(X_train[:100], y_train[:100])
    
    # Test
    print("\nTesting predictions...")
    correct = 0
    for i in range(len(X_test)):
        pred, conf, _ = proto_net.predict(X_test[i:i+1])
        if pred == y_test[i]:
            correct += 1
    
    print(f"Accuracy: {correct/len(X_test)*100:.2f}%")
    
    # Save
    proto_net.save()