# training/data_loader.py

import numpy as np
from pathlib import Path
from tqdm import tqdm
import random
from sklearn.model_selection import train_test_split
import sys

sys.path.append(str(Path(__file__).parent.parent))

from utils.audio_utils import AudioProcessor, augment_audio
from config import (
    GENERATED_AUDIO_DIR,
    REAL_DATASET_DIR,
    TRAINING_DATASETS,
    ADAPTIVE_DATASETS,
    AUDIO_CONFIG,
    LABELS
)


class DeepfakeDataLoader:
    """Data loader for deepfake audio detection using real datasets."""

    def __init__(self, audio_config=None):
        self.audio_config = audio_config or AUDIO_CONFIG

        self.processor = AudioProcessor(
            sample_rate=self.audio_config['sample_rate'],
            duration=self.audio_config['duration'],
            n_mfcc=self.audio_config['n_mfcc'],
            n_mels=self.audio_config['n_mels'],
            hop_length=self.audio_config['hop_length'],
            n_fft=self.audio_config['n_fft']
        )

    def load_dataset(self, dataset_name, label, max_samples=None, augment=False):
        """Load audio files from a specific dataset folder."""
        
        dataset_path = GENERATED_AUDIO_DIR / dataset_name

        if not dataset_path.exists():
            print(f"⚠️  Dataset not found: {dataset_path}")
            return [], []

        audio_extensions = ['.wav', '.mp3', '.flac']
        audio_files = []

        for ext in audio_extensions:
            audio_files.extend(list(dataset_path.rglob(f"*{ext}")))

        if max_samples and len(audio_files) > max_samples:
            audio_files = random.sample(audio_files, max_samples)

        features = []
        labels = []

        print(f"Loading {dataset_name} ({len(audio_files)} files)...")

        for audio_file in tqdm(audio_files, desc=dataset_name[:30]):
            try:
                mel_spec = self.processor.preprocess_audio(str(audio_file))

                if mel_spec is not None:
                    # Normalize to [0, 1]
                    mel_spec = (mel_spec - mel_spec.min()) / (
                        mel_spec.max() - mel_spec.min() + 1e-8
                    )

                    features.append(mel_spec)
                    labels.append(label)
            except Exception as e:
                # Skip problematic files
                continue

        print(f"  ✓ Loaded {len(features)} samples from {dataset_name}")
        return features, labels

    def load_real_dataset(self, max_samples=None, augment=False):
        """Load real speech dataset (LJSpeech)."""
        
        dataset_path = REAL_DATASET_DIR

        if not dataset_path.exists():
            print(f"⚠️  Real dataset not found: {dataset_path}")
            return [], []

        audio_files = list(dataset_path.rglob("*.wav"))

        if max_samples and len(audio_files) > max_samples:
            audio_files = random.sample(audio_files, max_samples)

        features = []
        labels = []

        print(f"Loading REAL dataset ({len(audio_files)} files)...")

        for audio_file in tqdm(audio_files, desc="LJSpeech-1.1"):
            try:
                mel_spec = self.processor.preprocess_audio(str(audio_file))

                if mel_spec is not None:
                    # Normalize to [0, 1]
                    mel_spec = (mel_spec - mel_spec.min()) / (
                        mel_spec.max() - mel_spec.min() + 1e-8
                    )

                    features.append(mel_spec)
                    labels.append(LABELS["real"])
            except Exception as e:
                continue

        print(f"  ✓ Loaded {len(features)} real samples")
        return features, labels

    def load_training_data(self, max_samples_per_dataset=500):
        """Load all training datasets (fake + real)."""
        
        all_features = []
        all_labels = []

        print("\n" + "="*60)
        print("LOADING TRAINING DATA")
        print("="*60)

        # Load fake audio datasets
        print("\n📂 Loading FAKE audio datasets...")
        for dataset_name in TRAINING_DATASETS:
            features, labels = self.load_dataset(
                dataset_name,
                LABELS["fake"],
                max_samples=max_samples_per_dataset
            )
            all_features.extend(features)
            all_labels.extend(labels)

        fake_count = len(all_features)
        print(f"\n✓ Total FAKE samples: {fake_count}")

        # Load real audio dataset
        print("\n📂 Loading REAL audio dataset...")
        # Balance real samples with fake samples
        real_samples_needed = fake_count  # 1:1 ratio
        
        features, labels = self.load_real_dataset(
            max_samples=real_samples_needed
        )
        all_features.extend(features)
        all_labels.extend(labels)

        real_count = len(features)
        print(f"✓ Total REAL samples: {real_count}")

        print("\n" + "="*60)
        print(f"TOTAL SAMPLES: {len(all_features)}")
        print(f"  Real: {real_count}")
        print(f"  Fake: {fake_count}")
        print("="*60)

        return np.array(all_features), np.array(all_labels)

    def load_adaptive_data(self, max_samples=100):
        """Load adaptive learning datasets (new unseen generators)."""
        
        all_features = []
        all_labels = []
        generator_labels = []

        print("\n📂 Loading ADAPTIVE datasets...")
        for i, dataset_name in enumerate(ADAPTIVE_DATASETS):
            features, labels = self.load_dataset(
                dataset_name,
                LABELS["fake"],
                max_samples=max_samples
            )

            all_features.extend(features)
            all_labels.extend(labels)
            generator_labels.extend([i] * len(features))

        print(f"✓ Total adaptive samples: {len(all_features)}")

        return (
            np.array(all_features),
            np.array(all_labels),
            np.array(generator_labels)
        )

    # In training/data_loader.py, update the prepare_data method:

    def prepare_data(self, test_size=0.2, val_size=0.1, max_samples=500):
        """Prepare train, validation, and test sets."""
        
        X, y = self.load_training_data(max_samples_per_dataset=max_samples)

        if len(X) == 0:
            raise ValueError("No data loaded! Check your dataset paths.")

        # Add channel dimension for CNN
        X = np.expand_dims(X, axis=-1)
        
        # Ensure labels are 1D
        if len(y.shape) > 1:
            y = y.squeeze()
        y = y.astype(np.int32)

        # Split into train and test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )

        # Split train into train and validation
        X_train, X_val, y_train, y_val = train_test_split(
            X_train,
            y_train,
            test_size=val_size / (1 - test_size),
            random_state=42,
            stratify=y_train
        )

        print("\n" + "="*60)
        print("DATA SPLIT")
        print("="*60)
        print(f"Training:   {X_train.shape}, Labels: {y_train.shape} | Real: {sum(y_train==0)} | Fake: {sum(y_train==1)}")
        print(f"Validation: {X_val.shape}, Labels: {y_val.shape} | Real: {sum(y_val==0)} | Fake: {sum(y_val==1)}")
        print(f"Test:       {X_test.shape}, Labels: {y_test.shape} | Real: {sum(y_test==0)} | Fake: {sum(y_test==1)}")
        print("="*60)

        return (X_train, y_train), (X_val, y_val), (X_test, y_test)

    def create_pairs_for_siamese(self, X, y, num_pairs=1000):
        """Create pairs for Siamese network training."""
        pairs = []
        labels = []

        # Separate by class
        class_indices = {}
        for idx, label in enumerate(y):
            if label not in class_indices:
                class_indices[label] = []
            class_indices[label].append(idx)

        for _ in range(num_pairs):
            # Positive pair (same class) - 50%
            if random.random() < 0.5:
                label = random.choice(list(class_indices.keys()))
                if len(class_indices[label]) >= 2:
                    idx1, idx2 = random.sample(class_indices[label], 2)
                    pairs.append([X[idx1], X[idx2]])
                    labels.append(1)  # Similar
            # Negative pair (different classes) - 50%
            else:
                label1, label2 = 0, 1  # Real vs Fake
                if class_indices.get(label1) and class_indices.get(label2):
                    idx1 = random.choice(class_indices[label1])
                    idx2 = random.choice(class_indices[label2])
                    pairs.append([X[idx1], X[idx2]])
                    labels.append(0)  # Different

        pairs = np.array(pairs)
        labels = np.array(labels)

        return [pairs[:, 0], pairs[:, 1]], labels


class SyntheticDataGenerator:
    """
    Generate synthetic data for testing when real datasets aren't available.
    This is useful for testing the training pipeline without actual audio files.
    """

    def __init__(self, num_samples=1000, audio_config=None):
        self.num_samples = num_samples
        self.audio_config = audio_config or AUDIO_CONFIG

    def generate_synthetic_mel_spectrogram(self, is_fake=False):
        """Generate a synthetic mel spectrogram for testing."""
        n_mels = self.audio_config['n_mels']
        time_steps = self.audio_config['max_pad_len']

        # Create base pattern with some structure
        mel_spec = np.random.randn(n_mels, time_steps) * 0.3

        # Add harmonic patterns (simulate speech formants)
        for i in range(5):
            freq = np.random.randint(10, n_mels // 2)
            amplitude = np.random.uniform(1, 3)
            phase = np.random.uniform(0, 2 * np.pi)
            mel_spec[freq:freq+3, :] += amplitude * np.sin(
                np.linspace(0, 4 * np.pi, time_steps) + phase
            )

        # Add temporal structure
        envelope = np.exp(-np.linspace(0, 2, time_steps))
        mel_spec = mel_spec * envelope

        if is_fake:
            # Add artifacts typical of deepfakes
            # 1. Periodic noise patterns
            artifact_freq = np.random.randint(20, 60)
            mel_spec[artifact_freq, :] += np.random.randn(time_steps) * 0.5

            # 2. Unnatural smoothness (over-smoothing)
            from scipy.ndimage import gaussian_filter
            mel_spec = gaussian_filter(mel_spec, sigma=1.0)

            # 3. Spectral discontinuities
            if np.random.random() > 0.5:
                cut_point = np.random.randint(time_steps // 4, 3 * time_steps // 4)
                mel_spec[:, cut_point:cut_point+3] *= 0.5

        else:
            # Natural variations for real speech
            mel_spec += np.random.randn(n_mels, time_steps) * 0.2

            # Natural formant transitions
            for i in range(3):
                start_freq = np.random.randint(20, 80)
                mel_spec[start_freq:start_freq+5, :] += np.random.randn(5, time_steps) * 0.3

        # Normalize to [0, 1]
        mel_spec = mel_spec - mel_spec.min()
        mel_spec = mel_spec / (mel_spec.max() + 1e-8)

        return mel_spec

    def generate_dataset(self):
        """Generate a complete synthetic dataset."""
        print("\n" + "="*60)
        print("GENERATING SYNTHETIC DATA")
        print("="*60)
        print(f"Generating {self.num_samples} synthetic samples...")

        X = []
        y = []

        # Generate equal real and fake samples
        samples_per_class = self.num_samples // 2

        print(f"\n  Generating {samples_per_class} REAL samples...")
        for i in tqdm(range(samples_per_class), desc="Real"):
            mel_spec = self.generate_synthetic_mel_spectrogram(is_fake=False)
            X.append(mel_spec)
            y.append(0)  # Real

        print(f"\n  Generating {samples_per_class} FAKE samples...")
        for i in tqdm(range(samples_per_class), desc="Fake"):
            mel_spec = self.generate_synthetic_mel_spectrogram(is_fake=True)
            X.append(mel_spec)
            y.append(1)  # Fake

        X = np.array(X)
        y = np.array(y)

        # Shuffle
        indices = np.random.permutation(len(X))
        X = X[indices]
        y = y[indices]

        # Add channel dimension for CNN
        X = np.expand_dims(X, axis=-1)

        print(f"\n✓ Generated {len(X)} synthetic samples")
        print(f"  Shape: {X.shape}")
        print(f"  Real: {sum(y == 0)}")
        print(f"  Fake: {sum(y == 1)}")
        print("="*60)

        return X, y

    def prepare_data(self, test_size=0.2, val_size=0.1):
        """Prepare train, validation, and test sets from synthetic data."""
        X, y = self.generate_dataset()

        # Split into train and test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )

        # Split train into train and validation
        X_train, X_val, y_train, y_val = train_test_split(
            X_train,
            y_train,
            test_size=val_size / (1 - test_size),
            random_state=42,
            stratify=y_train
        )

        print("\n" + "="*60)
        print("SYNTHETIC DATA SPLIT")
        print("="*60)
        print(f"Training:   {X_train.shape}")
        print(f"Validation: {X_val.shape}")
        print(f"Test:       {X_test.shape}")
        print("="*60)

        return (X_train, y_train), (X_val, y_val), (X_test, y_test)


# Quick test
if __name__ == "__main__":
    print("Testing DeepfakeDataLoader...")
    
    # Test with real data
    try:
        loader = DeepfakeDataLoader()
        (X_train, y_train), (X_val, y_val), (X_test, y_test) = loader.prepare_data(
            max_samples=50
        )
        print("✓ Real data loader works!")
    except Exception as e:
        print(f"✗ Real data loader error: {e}")
    
    print("\nTesting SyntheticDataGenerator...")
    
    # Test with synthetic data
    try:
        generator = SyntheticDataGenerator(num_samples=100)
        X, y = generator.generate_dataset()
        print("✓ Synthetic data generator works!")
    except Exception as e:
        print(f"✗ Synthetic data generator error: {e}")