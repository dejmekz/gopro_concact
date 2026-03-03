
#!/usr/bin/env python3

import os
import subprocess
import sys

def is_wsl() -> bool:
    try:
        with open('/proc/version', 'r') as f:
            return 'microsoft' in f.read().lower()
    except FileNotFoundError:
        return False

if os.name == 'nt':
    print("Windows detected.")
    print("NOTE: ffmpeg must be installed manually: https://www.ffmpeg.org/download.html")
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'pymediainfo'], check=True)
    input("Press Enter to continue...")

elif is_wsl():
    print("WSL detected.")
    print("Installing system packages (requires sudo)...")
    subprocess.run(['sudo', 'apt-get', 'update'], check=True)
    subprocess.run(['sudo', 'apt-get', 'install', '-y', 'python3', 'python3-pip', 'ffmpeg', 'libmediainfo-dev'], check=True)
    print("Installing Python package...")
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'pymediainfo'], check=True)
    print("\nSetup complete.")
    print("Access Windows drives via /mnt/c/, /mnt/d/, etc.")

else:
    print("Linux/macOS detected.")
    print("NOTE: ensure ffmpeg and libmediainfo are installed via your package manager.")
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'pymediainfo'], check=True)
