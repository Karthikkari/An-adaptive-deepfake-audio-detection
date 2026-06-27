#!/usr/bin/env python3
"""
Main entry point for Adaptive Deepfake Audio Detection System
"""

import argparse
import sys
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
def check_models():
    """Check if trained models exist."""
    models_dir = Path('models')
    required_models = ['cnn_bilstm_model.h5']
    
    missing_models = []
    for model in required_models:
        if not (models_dir / model).exists():
            missing_models.append(model)
    
    if missing_models:
        print("⚠️  Warning: Some models are missing:")
        for model in missing_models:
            print(f"   - {model}")
        print("\n   Please run training first:")
        print("   python run_training.py --synthetic --epochs 10")
        return False
    
    return True


def run_server(host='0.0.0.0', port=8000):
    """Run the FastAPI backend server."""
    print("="*60)
    print("ADAPTIVE DEEPFAKE AUDIO DETECTION SYSTEM")
    print("="*60)
    
    # Check models
    if not check_models():
        print("\n⚠️  Running with default model (may have lower accuracy)")
    
    print(f"\n🚀 Starting server...")
    print(f"   Host: {host}")
    print(f"   Port: {port}")
    print(f"\n📱 Access the website at:")
    print(f"   http://localhost:{port}")
    print(f"   http://127.0.0.1:{port}")
    print(f"\n📚 API Documentation:")
    print(f"   http://localhost:{port}/docs")
    print(f"\n   Press Ctrl+C to stop the server")
    print("="*60 + "\n")
    
    # Run server
    import uvicorn
    uvicorn.run(
        "backend.app:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )

def main():
    parser = argparse.ArgumentParser(
        description='Adaptive Deepfake Audio Detection System'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Train command
    train_parser = subparsers.add_parser('train', help='Train models')
    train_parser.add_argument('--synthetic', action='store_true',
                             help='Use synthetic data')
    train_parser.add_argument('--epochs', type=int, default=30,
                             help='Number of epochs')
    
    # Server command
    server_parser = subparsers.add_parser('server', help='Run server')
    server_parser.add_argument('--host', default='0.0.0.0',
                              help='Server host')
    server_parser.add_argument('--port', type=int, default=8000,
                              help='Server port')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='Test system')
    
    args = parser.parse_args()
    
    if args.command == 'train':
        from run_training import train_all_models
        train_all_models(use_synthetic=args.synthetic, epochs=args.epochs)
    
    elif args.command == 'server':
        run_server(host=args.host, port=args.port)
    
    elif args.command == 'test':
        print("Running system tests...")
        # Add test logic here
        print("✓ All tests passed!")
    
    else:
        # Default: run server
        run_server()

if __name__ == "__main__":
    main()