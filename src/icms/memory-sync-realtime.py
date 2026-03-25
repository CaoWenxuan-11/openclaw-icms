#!/usr/bin/env python3
"""
OpenClaw 实时记忆同步器
通过监控 transcript 文件变化，实现对话实时同步到记忆数据库
"""

import os
import sys
import json
import time
import sqlite3
from datetime import datetime
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# 添加记忆系统路径
sys.path.insert(0, os.path.expanduser('~/.openclaw/skills/memory-system'))

try:
    from openclaw_bridge import get_memory_bridge
    MEMORY_BRIDGE_AVAILABLE = True
except ImportError:
    MEMORY_BRIDGE_AVAILABLE = False
    print("⚠️ 记忆桥接器未加载")

class TranscriptHandler(FileSystemEventHandler):
    """监控 transcript 文件变化"""
    
    def __init__(self):
        self.last_position = {}
        self.bridge = get_memory_bridge() if MEMORY_BRIDGE_AVAILABLE else None
        self.processed_hashes = set()
        
    def on_modified(self, event):
        if event.is_directory:
            return
        
        if event.src_path.endswith('.jsonl'):
            self.process_transcript(event.src_path)
    
    def on_created(self, event):
        if event.is_directory:
            return
            
        if event.src_path.endswith('.jsonl'):
            self.last_position[event.src_path] = 0
            self.process_transcript(event.src_path)
    
    def process_transcript(self, filepath):
        """处理 transcript 文件"""
        try:
            # 获取上次读取位置
            last_pos = self.last_position.get(filepath, 0)
            
            # 读取新内容
            with open(filepath, 'r', encoding='utf-8') as f:
                f.seek(last_pos)
                new_lines = f.readlines()
                self.last_position[filepath] = f.tell()
            
            # 处理每一行
            for line in new_lines:
                self.process_message(line.strip())
                
        except Exception as e:
            print(f"处理文件错误 {filepath}: {e}")
    
    def process_message(self, line):
        """处理单条消息"""
        if not line:
            return
            
        try:
            data = json.loads(line)
            
            # 去重检查
            msg_hash = hash(line)
            if msg_hash in self.processed_hashes:
                return
            self.processed_hashes.add(msg_hash)
            
            # 限制 hash 集合大小
            if len(self.processed_hashes) > 10000:
                self.processed_hashes.clear()
            
            # 提取消息内容
            msg_type = data.get('type', '')
            
            if msg_type == 'message':
                message = data.get('message', {})
                content_list = message.get('content', [])
                role = message.get('role', 'unknown')
                
                # 提取文本内容
                text_content = []
                for item in content_list:
                    if isinstance(item, dict) and 'text' in item:
                        text_content.append(item['text'])
                
                full_text = '\n'.join(text_content)
                
                if full_text and self.bridge:
                    # 判断重要性
                    importance = self._determine_importance(full_text, role)
                    
                    # 同步到记忆系统
                    self.bridge.on_message(role, full_text, importance)
                    
                    # 实时输出（调试用）
                    timestamp = datetime.now().strftime('%H:%M:%S')
                    print(f"[{timestamp}] {role}: {full_text[:80]}...")
                    
        except json.JSONDecodeError:
            pass
        except Exception as e:
            print(f"处理消息错误: {e}")
    
    def _determine_importance(self, content, role):
        """判断消息重要性"""
        content_lower = content.lower()
        
        # Critical: 关键信息
        critical_patterns = ['uuid', '密钥', '密码', 'token', 'key', 'api_key', 'secret']
        for pattern in critical_patterns:
            if pattern in content_lower:
                return 'critical'
        
        # High: 重要操作
        high_patterns = ['✅', '完成', '成功', '部署', '安装', '配置', '创建', '生成']
        for pattern in high_patterns:
            if pattern in content:
                return 'high'
        
        # Normal: 普通对话
        if role == 'user':
            return 'normal'
        
        # Low: 系统消息
        return 'low'

def find_transcript_dirs():
    """查找所有 transcript 目录"""
    dirs = []
    
    # OpenClaw agents sessions 目录
    agents_dir = Path.home() / '.openclaw' / 'agents'
    if agents_dir.exists():
        for agent_dir in agents_dir.iterdir():
            sessions_dir = agent_dir / 'sessions'
            if sessions_dir.exists():
                dirs.append(str(sessions_dir))
                print(f"📁 找到 agent sessions: {sessions_dir}")
    
    # 旧版 workspace 目录（兼容）
    main_workspace = Path.home() / '.openclaw' / 'workspace'
    if (main_workspace / '.openclaw' / 'sessions').exists():
        dirs.append(str(main_workspace / '.openclaw' / 'sessions'))
    
    # Telegram workspace
    telegram_workspace = Path.home() / '.openclaw' / 'workspace-telegram'
    if (telegram_workspace / '.openclaw' / 'sessions').exists():
        dirs.append(str(telegram_workspace / '.openclaw' / 'sessions'))
    
    # 备用位置
    backup_dirs = [
        '/media/nidhogg/新加卷/clawtest/transcripts',
        Path.home() / '.openclaw' / 'transcripts',
        Path.home() / '.openclaw' / 'cron' / 'runs',
    ]
    
    for d in backup_dirs:
        if os.path.exists(d):
            dirs.append(str(d))
    
    return dirs

def main():
    """主函数"""
    print("🧠 OpenClaw 实时记忆同步器启动...")
    print("=" * 50)
    
    # 查找监控目录
    watch_dirs = find_transcript_dirs()
    
    if not watch_dirs:
        print("⚠️ 未找到 transcript 目录，使用默认路径")
        watch_dirs = [str(Path.home() / '.openclaw' / 'workspace' / '.openclaw' / 'sessions')]
    
    print(f"📁 监控目录 ({len(watch_dirs)} 个):")
    for d in watch_dirs:
        print(f"   - {d}")
    
    # 创建监控器
    observer = Observer()
    handler = TranscriptHandler()
    
    # 添加监控路径
    for watch_dir in watch_dirs:
        if os.path.exists(watch_dir):
            observer.schedule(handler, watch_dir, recursive=True)
            print(f"✅ 已监控: {watch_dir}")
            
            # 初始化现有文件
            for jsonl_file in Path(watch_dir).rglob('*.jsonl'):
                handler.last_position[str(jsonl_file)] = jsonl_file.stat().st_size
                print(f"   📄 初始化: {jsonl_file.name}")
    
    # 启动监控
    observer.start()
    print("\n🚀 实时监控运行中...")
    print("按 Ctrl+C 停止\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 停止监控...")
        observer.stop()
    
    observer.join()
    print("✅ 已退出")

if __name__ == '__main__':
    main()
