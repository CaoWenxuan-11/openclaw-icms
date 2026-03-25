#!/bin/bash
# OpenClaw ICMS 安装脚本 v2.0

set -e

echo "🦞 OpenClaw ICMS v2.0 安装程序"
echo "================================"

# 检查 Python 版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python 版本: $python_version"

# 创建目录
echo "📁 创建目录..."
mkdir -p ~/.cache/openclaw-memory
mkdir -p ~/.openclaw/memory
mkdir -p ~/backups/openclaw-memory
mkdir -p ~/.config/systemd/user

# 安装依赖
echo "📦 安装依赖..."
pip3 install watchdog -q

# 安装 ICMS
echo "🔧 安装 ICMS..."
pip3 install -e . -q

# 复制同步脚本
echo "📝 配置实时同步..."
cp src/icms/memory-sync-realtime.py ~/.openclaw/hooks/
chmod +x ~/.openclaw/hooks/memory-sync-realtime.py

# 创建 systemd 服务
echo "⚙️  创建系统服务..."

cat > ~/.config/systemd/user/openclaw-icms-sync.service << 'EOF'
[Unit]
Description=OpenClaw ICMS Real-time Sync
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 %h/.openclaw/hooks/memory-sync-realtime.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=default.target
EOF

# 启用服务
systemctl --user daemon-reload
systemctl --user enable openclaw-icms-sync.service
systemctl --user start openclaw-icms-sync.service

echo ""
echo "✅ 安装完成!"
echo ""
echo "📊 服务状态:"
systemctl --user status openclaw-icms-sync --no-pager 2>&1 | head -10

echo ""
echo "🚀 使用指南:"
echo "  icms status    - 查看状态"
echo "  icms recall    - 回忆内容"
echo "  icms backup    - 手动备份"
echo ""
echo "配置文件: ~/.openclaw/openclaw.json"
