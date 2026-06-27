# backend/config.py

import os
from pathlib import Path

# API Configuration
API_CONFIG = {
    'host': '0.0.0.0',
    'port': 8000,
    'debug': True,
    'cors_origins': ['*'],
    'max_file_size': 50 * 1024 * 1024,  # 50MB
    'allowed_extensions': [
        '.wav', '.mp3', '.flac', '.ogg', '.m4a',  # Standard formats
        '.weba', '.webm', '.opus',  # Web/Browser formats  
        '.aac', '.wma', '.aiff', '.aif'  # Additional formats
    ]
}

# Paths
BACKEND_DIR = Path(__file__).parent
PROJECT_DIR = BACKEND_DIR.parent
MODELS_DIR = PROJECT_DIR / 'models'
TEMP_DIR = PROJECT_DIR / 'temp'

# Create directories
TEMP_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)