#!/usr/bin/env python3
"""
Quick test to verify data loading works correctly
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

def quick_test():
    """Quick test of data loading."""
    
    print("="*80)
    print("QUICK DATA LOADING TEST")
    print("="*80)
    
    print("\n[1/4] Importing modules...")
    try:
        from training.data_loader import DeepfakeDataLoader
        from config import TRAINING_DATASETS, ADAPTIVE_DATASETS
        print("✓ Imports successful")
    except Exception as e:
        print(f"✗ Import error: {e}")
        return
    
    print("\n[2/4] Initializing data loader...")
    loader = DeepfakeDataLoader()
    print("✓ Data loader initialized")
    
    print("\n[3/4] Testing data loading (max 10 files per dataset)...")
    
    # Test training datasets
    print("\nTraining Datasets:")
    for dataset in TRAINING_DATASETS[:3]:  # Test first 3
        try:
            features, labels = loader.load_dataset(
                dataset, 
                label=1,  # Fake
                max_samples=10
            )
            print(f"  ✓ {dataset:45} → {len(features)} samples loaded")
        except Exception as e:
            print(f"  ✗ {dataset:45} → Error: {e}")
    
    # Test real dataset
    print("\nReal Dataset:")
    try:
        features, labels = loader.load_real_dataset(max_samples=10)
        print(f"  ✓ LJSpeech-1.1                                   → {len(features)} samples loaded")
    except Exception as e:
        print(f"  ✗ LJSpeech-1.1                                   → Error: {e}")
    
    print("\n[4/4] Testing full data preparation...")
    try:
        (X_train, y_train), (X_val, y_val), (X_test, y_test) = loader.prepare_data(
            max_samples=50  # Small test
        )
        
        print(f"\n✓ Data preparation successful!")
        print(f"  Training:   {X_train.shape}")
        print(f"  Validation: {X_val.shape}")
        print(f"  Test:       {X_test.shape}")
        print(f"\n  Real samples in training: {sum(y_train == 0)}")
        print(f"  Fake samples in training: {sum(y_train == 1)}")
        
    except Exception as e:
        print(f"✗ Data preparation failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*80)
    print("TEST COMPLETE")
    print("="*80)
    print("\nIf all tests passed, you can proceed with full training:")
    print("  python run_training.py --epochs 30")
    print("="*80)


if __name__ == "__main__":
    quick_test()