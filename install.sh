#!/bin/bash
set -e

echo "Installing OpenClaw ICMS..."

# Create directories
mkdir -p ~/.cache/openclaw-icms
mkdir -p ~/.config/openclaw-icms
mkdir -p ~/backups/openclaw-icms

# Install Python package
pip3 install --user -e .

echo "✅ Installation complete!"
echo ""
echo "Quick start:"
echo "  from icms import remember, recall"
echo "  remember('test', importance='high')"
