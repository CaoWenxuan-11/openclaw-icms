#!/usr/bin/env python3
"""
ICMS 命令行接口
"""

import sys
import json
from .openclaw_bridge import get_memory_bridge

def main():
    """主入口"""
    if len(sys.argv) < 2:
        print("OpenClaw ICMS v2.0")
        print("Usage: icms <command> [options]")
        print("")
        print("Commands:")
        print("  status     查看记忆系统状态")
        print("  recall     回忆内容")
        print("  backup     手动备份")
        print("  summary    获取摘要")
        return
    
    command = sys.argv[1]
    bridge = get_memory_bridge()
    
    if command == 'status':
        status = bridge.hpms.get_stats()
        print(json.dumps(status, indent=2))
    
    elif command == 'recall':
        query = sys.argv[2] if len(sys.argv) > 2 else ''
        results = bridge.hpms.recall(query)
        print(f"找到 {len(results)} 条记忆:")
        for r in results:
            print(f"  [{r.get('category', 'unknown')}] {r.get('content', '')[:60]}...")
    
    elif command == 'backup':
        bridge.hpms._sync_to_hdd()
        print("✅ 备份完成")
    
    elif command == 'summary':
        print("记忆摘要功能开发中...")
    
    else:
        print(f"未知命令: {command}")

if __name__ == '__main__':
    main()
