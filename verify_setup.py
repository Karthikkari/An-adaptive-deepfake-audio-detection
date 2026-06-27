#!/usr/bin/env python3
"""
Verify the complete project setup with your custom paths
"""

from pathlib import Path
import sys

def verify_setup():
    """Verify all paths and datasets."""
    
    print("="*80)
    print("ADAPTIVE DEEPFAKE DETECTOR - SETUP VERIFICATION")
    print("="*80)
    
    # Import configuration
    try:
        from config import (
            PROJECT_DIR, DATASET_ROOT, GENERATED_AUDIO_DIR, 
            REAL_DATASET_DIR, MODELS_DIR, TEMP_DIR,
            TRAINING_DATASETS, ADAPTIVE_DATASETS
        )
    except ImportError as e:
        print(f"\n✗ Error importing config: {e}")
        print("  Make sure you're running from the project directory:")
        print("  C:/Users/Karthik/Desktop/adaptive-deepfake-detector")
        return False
    
    print("\n" + "─"*80)
    print("1. PROJECT STRUCTURE")
    print("─"*80)
    
    paths_to_check = {
        "Project Directory": PROJECT_DIR,
        "Models Directory": MODELS_DIR,
        "Temp Directory": TEMP_DIR,
        "Dataset Root (D:)": DATASET_ROOT,
        "Generated Audio": GENERATED_AUDIO_DIR,
        "Real Speech (LJSpeech)": REAL_DATASET_DIR
    }
    
    all_exist = True
    for name, path in paths_to_check.items():
        exists = path.exists()
        status = "✓" if exists else "✗"
        print(f"  {status} {name:25} → {path}")
        if not exists:
            all_exist = False
    
    # Check dataset folders
    print("\n" + "─"*80)
    print("2. TRAINING DATASETS (8 Fake Generators)")
    print("─"*80)
    
    training_stats = []
    for dataset in TRAINING_DATASETS:
        dataset_path = GENERATED_AUDIO_DIR / dataset
        exists = dataset_path.exists()
        
        if exists:
            # Count audio files
            audio_files = (
                list(dataset_path.rglob("*.wav")) +
                list(dataset_path.rglob("*.mp3")) +
                list(dataset_path.rglob("*.flac"))
            )
            count = len(audio_files)
            
            # Calculate size
            total_size = sum(f.stat().st_size for f in audio_files if f.is_file())
            size_mb = total_size / (1024 * 1024)
            
            print(f"  ✓ {dataset:45} | {count:5} files | {size_mb:8.1f} MB")
            training_stats.append((dataset, count, size_mb))
        else:
            print(f"  ✗ {dataset:45} | NOT FOUND")
            all_exist = False
    
    # Check adaptive datasets
    print("\n" + "─"*80)
    print("3. ADAPTIVE DATASETS (2 New Generators for One-Shot Learning)")
    print("─"*80)
    
    adaptive_stats = []
    for dataset in ADAPTIVE_DATASETS:
        dataset_path = GENERATED_AUDIO_DIR / dataset
        exists = dataset_path.exists()
        
        if exists:
            audio_files = (
                list(dataset_path.rglob("*.wav")) +
                list(dataset_path.rglob("*.mp3")) +
                list(dataset_path.rglob("*.flac"))
            )
            count = len(audio_files)
            total_size = sum(f.stat().st_size for f in audio_files if f.is_file())
            size_mb = total_size / (1024 * 1024)
            
            print(f"  ✓ {dataset:45} | {count:5} files | {size_mb:8.1f} MB")
            adaptive_stats.append((dataset, count, size_mb))
        else:
            print(f"  ✗ {dataset:45} | NOT FOUND")
            all_exist = False
    
    # Check real speech dataset
    print("\n" + "─"*80)
    print("4. REAL SPEECH DATASET")
    print("─"*80)
    
    if REAL_DATASET_DIR.exists():
        real_audio = list(REAL_DATASET_DIR.rglob("*.wav"))
        count = len(real_audio)
        total_size = sum(f.stat().st_size for f in real_audio if f.is_file())
        size_mb = total_size / (1024 * 1024)
        
        print(f"  ✓ LJSpeech-1.1/wavs                          | {count:5} files | {size_mb:8.1f} MB")
    else:
        print(f"  ✗ LJSpeech-1.1/wavs                          | NOT FOUND")
        print(f"     Expected at: {REAL_DATASET_DIR}")
        all_exist = False
    
    # Check Python files
    print("\n" + "─"*80)
    print("5. PROJECT FILES")
    print("─"*80)
    
    required_files = [
        "config.py",
        "main.py",
        "run_training.py",
        "requirements.txt",
        "training/data_loader.py",
        "training/train_cnn.py",
        "training/train_cnn_lstm.py",
        "training/train_cnn_bilstm.py",
        "oneshot_learning/siamese_model.py",
        "oneshot_learning/prototypical_network.py",
        "oneshot_learning/adaptive_update.py",
        "backend/app.py",
        "backend/predictor.py",
        "backend/preprocessing.py",
        "utils/audio_utils.py",
        "utils/visualization.py",
        "frontend/index.html",
        "frontend/detect.html",
        "frontend/adaptive.html",
        "frontend/css/style.css",
        "frontend/js/script.js"
    ]
    
    files_ok = True
    for file_path in required_files:
        full_path = PROJECT_DIR / file_path
        exists = full_path.exists()
        status = "✓" if exists else "✗"
        
        if not exists:
            print(f"  {status} {file_path}")
            files_ok = False
    
    if files_ok:
        print(f"  ✓ All {len(required_files)} required files present")
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    
    total_training = len(training_stats)
    total_adaptive = len(adaptive_stats)
    total_files = sum(stat[1] for stat in training_stats)
    total_adaptive_files = sum(stat[1] for stat in adaptive_stats)
    
    print(f"\nTraining Datasets:     {total_training}/8")
    print(f"Adaptive Datasets:     {total_adaptive}/2")
    print(f"Total Training Files:  {total_files}")
    print(f"Total Adaptive Files:  {total_adaptive_files}")
    
    real_count = len(list(REAL_DATASET_DIR.rglob("*.wav"))) if REAL_DATASET_DIR.exists() else 0
    print(f"Real Speech Files:     {real_count}")
    
    print("\n" + "="*80)
    
    if all_exist and files_ok:
        print("✓ SETUP COMPLETE - Ready to train!")
        print("\nNext steps:")
        print("  1. Activate virtual environment:")
        print("     venv\\Scripts\\activate")
        print("\n  2. Install dependencies:")
        print("     pip install -r requirements.txt")
        print("\n  3. Train models:")
        print("     python run_training.py --epochs 30")
        print("\n  4. Start server:")
        print("     python main.py")
    else:
        print("⚠️  SETUP INCOMPLETE - Issues found")
        print("\nMissing items:")
        
        if not all_exist:
            print("  - Some datasets are missing")
            print("    → Check D:/deepfake_datasets/generated_audio/")
            print("    → Ensure all 10 generator folders are present")
        
        if not files_ok:
            print("  - Some code files are missing")
            print("    → Ensure all Python and frontend files are created")
    
    print("="*80)
    
    return all_exist and files_ok


if __name__ == "__main__":
    success = verify_setup()
    sys.exit(0 if success else 1)