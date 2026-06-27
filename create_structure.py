import os
from pathlib import Path

# Project structure
folders = [
    'datasets',
    'training',
    'oneshot_learning',
    'backend',
    'frontend/css',
    'frontend/js',
    'utils',
    'models',
    'temp',
    'logs'
]

files = {
    'training/__init__.py': '',
    'oneshot_learning/__init__.py': '',
    'backend/__init__.py': '',
    'utils/__init__.py': '',
    'models/.gitkeep': '',
    'temp/.gitkeep': '',
    'logs/.gitkeep': '',
}

print("Creating project structure...")

for folder in folders:
    Path(folder).mkdir(parents=True, exist_ok=True)
    print(f"✓ Created {folder}/")

for file_path, content in files.items():
    Path(file_path).write_text(content)
    print(f"✓ Created {file_path}")

print("\n✓ Project structure created successfully!")