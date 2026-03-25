#!/bin/bash
# 高性能记忆系统快速启动

echo "🧠 OpenClaw 高性能记忆系统 (HPMS)"
echo "=================================="
echo ""

# 检查目录
mkdir -p ~/.cache/openclaw-memory
mkdir -p ~/.openclaw/memory
mkdir -p ~/backups/openclaw-memory

echo "📁 存储位置:"
echo "  SSD:  ~/.cache/openclaw-memory"
echo "  HDD:  ~/.openclaw/memory"
echo "  Archive: ~/backups/openclaw-memory"
echo ""

# 测试系统
echo "🧪 测试记忆系统..."
python3 ~/.openclaw/skills/memory-system/hpms.py 2>&1 | head -20

echo ""
echo "✅ 系统就绪"
echo ""
echo "常用命令:"
echo "  查看状态: python3 ~/.openclaw/skills/memory-system/openclaw_bridge.py status"
echo "  回忆内容: python3 ~/.openclaw/skills/memory-system/openclaw_bridge.py recall --query '关键词'"
echo "  手动备份: python3 ~/.openclaw/skills/memory-system/openclaw_bridge.py backup"
echo ""
echo "启用后台服务:"
echo "  sudo systemctl enable --now openclaw-memory.service"
