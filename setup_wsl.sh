#!/bin/bash

# GoPro Concat - WSL setup script
# Run once to install all dependencies.

set -e

echo "=== GoPro Concat WSL Setup ==="

echo ""
echo "--- Installing system packages ---"
sudo apt-get update
sudo apt-get install -y python3 python3-pip ffmpeg libmediainfo-dev

echo ""
echo "--- Installing Python package ---"
pip3 install pymediainfo

echo ""
echo "=== Setup complete ==="
echo ""
echo "Usage examples:"
echo ""
echo "  Concat each video group into separate files:"
echo "    python3 gopro_main.py -s /mnt/d/GoPro/ -o /mnt/d/Output/"
echo ""
echo "  Concat everything into one single file:"
echo "    python3 gopro_main.py -s /mnt/d/GoPro/ -o /mnt/d/Output/ -a"
echo ""
echo "  With debug output:"
echo "    python3 gopro_main.py -s /mnt/d/GoPro/ -o /mnt/d/Output/ -d"
echo ""
echo "NOTE: Windows drives are accessible under /mnt/<drive-letter>/"
echo "      e.g. C:\\ -> /mnt/c/    D:\\ -> /mnt/d/"
