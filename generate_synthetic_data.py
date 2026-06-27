#!/usr/bin/env python3
"""
Generate synthetic data for testing the deepfake detection system
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from training.data_loader import SyntheticDataGenerator
import numpy as np

def main():
    print("="*60)
    print("SYNTHETIC DATA GENERATOR")
    print("="*60)
    
    print("\nGenerating synthetic training data...")
    
    # Generate data
    generator = SyntheticDataGenerator(num_samples=2000)
    X, y = generator.generate_dataset()
    
    # Create datasets directory if it doesn't exist
    Path('datasets').mkdir(exist_ok=True)
    
    # Save to numpy files
    np.save('datasets/synthetic_X.npy', X)
    np.save('datasets/synthetic_y.npy', y)
    
    print(f"\n✓ Generated {len(X)} samples")
    print(f"  - Shape: {X.shape}")
    print(f"  - Real samples: {np.sum(y == 0)}")
    print(f"  - Fake samples: {np.sum(y == 1)}")
    print(f"\n✓ Saved to:")
    print(f"  - datasets/synthetic_X.npy")
    print(f"  - datasets/synthetic_y.npy")
    print("\n" + "="*60)
    print("You can now train the models:")
    print("  python run_training.py --synthetic --epochs 10")
    print("="*60)

if __name__ == "__main__":
    main()