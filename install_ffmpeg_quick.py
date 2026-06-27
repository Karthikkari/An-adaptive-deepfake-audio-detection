#!/usr/bin/env python3
"""Quick FFmpeg installer for Windows"""

import urllib.request
import zipfile
import os
from pathlib import Path
import sys

def download_with_progress(url, filename):
    """Download with progress bar."""
    def reporthook(count, block_size, total_size):
        percent = int(count * block_size * 100 / total_size)
        sys.stdout.write(f"\rDownloading: {percent}%")
        sys.stdout.flush()
    
    urllib.request.urlretrieve(url, filename, reporthook)
    print()

def install_ffmpeg():
    """Download and install ffmpeg."""
    print("="*60)
    print("INSTALLING FFMPEG FOR WINDOWS")
    print("="*60)
    
    # Create directory
    ffmpeg_dir = Path("C:/ffmpeg")
    
    if (ffmpeg_dir / "bin" / "ffmpeg.exe").exists():
        print("✓ FFmpeg already installed at C:/ffmpeg")
        print("\nAdding to PATH...")
        os.environ['PATH'] = str(ffmpeg_dir / "bin") + os.pathsep + os.environ['PATH']
        print("✓ Added to current session PATH")
        print("\nTo add permanently:")
        print("  1. Open System Properties → Environment Variables")
        print("  2. Edit PATH")
        print("  3. Add: C:\\ffmpeg\\bin")
        return
    
    print("\nDownloading FFmpeg (this may take a few minutes)...")
    
    url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
    zip_path = "ffmpeg.zip"
    
    try:
        download_with_progress(url, zip_path)
        
        print("\nExtracting...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(".")
        
        # Find extracted folder
        extracted = [f for f in Path(".").iterdir() if f.is_dir() and f.name.startswith('ffmpeg-')]
        
        if extracted:
            # Create C:\ffmpeg
            ffmpeg_dir.mkdir(parents=True, exist_ok=True)
            
            # Copy bin folder
            import shutil
            src_bin = extracted[0] / "bin"
            dst_bin = ffmpeg_dir / "bin"
            
            if dst_bin.exists():
                shutil.rmtree(dst_bin)
            
            shutil.copytree(src_bin, dst_bin)
            
            # Cleanup
            shutil.rmtree(extracted[0])
            os.remove(zip_path)
            
            print("✓ FFmpeg installed to C:\\ffmpeg")
            
            # Add to PATH
            os.environ['PATH'] = str(dst_bin) + os.pathsep + os.environ['PATH']
            
            print("\n" + "="*60)
            print("INSTALLATION COMPLETE")
            print("="*60)
            print("\nFFmpeg location: C:\\ffmpeg\\bin")
            print("\nTo make PATH permanent:")
            print("  1. Press Win + X → System")
            print("  2. Advanced system settings → Environment Variables")
            print("  3. Under System Variables, select Path → Edit")
            print("  4. Click New, add: C:\\ffmpeg\\bin")
            print("  5. Click OK on all dialogs")
            print("\nRestart your terminal after adding to PATH")
            print("="*60)
            
            # Test
            import subprocess
            result = subprocess.run([str(dst_bin / 'ffmpeg.exe'), '-version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("\n✓ FFmpeg is working!")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nManual installation:")
        print("  1. Download: https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip")
        print("  2. Extract to C:\\ffmpeg")
        print("  3. Add C:\\ffmpeg\\bin to PATH")

if __name__ == "__main__":
    install_ffmpeg()