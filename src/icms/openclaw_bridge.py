#!/usr/bin/env python3
"""
OpenClaw 记忆系统集成
实现上下文实时同步、优化归档、快速回忆
"""

import os
import sys
import json
from datetime import datetime

# 添加路径
sys.path.insert(0, os.path.expanduser('~/.openclaw/skills/memory-system'))
sys.path.insert(0, os.path.expanduser('~/.openclaw/skills/context-manager'))

try:
    from hpms import get_memory_system
    HPMS_AVAILABLE = True
except ImportError:
    HPMS_AVAILABLE = False
    print("⚠️ HPMS 未加载")

class OpenClawMemoryBridge:
    """OpenClaw 记忆桥接器"""
    
    def __init__(self):
        self.hpms = get_memory_system() if HPMS_AVAILABLE else None
        self.session_cache = []
        
    def on_message(self, role, content, importance='normal'):
        """消息回调 - 实时同步到记忆系统
        
        Args:
            role: user/assistant/system
            content: 消息内容
            importance: 重要性级别
        """
        if not self.hpms:
            return
            
        # 缓存到会话
        self.session_cache.append({
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })
        
        # 判断是否需要存储到长期记忆
        should_remember = self._should_remember(content, importance)
        
        if should_remember:
            # 提取标签
            tags = self._extract_tags(content)
            
            # 存储到记忆系统
            self.hpms.store_memory(
                content=content,
                category=importance,
                tags=tags,
                context=self.session_cache[-10:]  # 最近10轮上下文
            )
            
    def _should_remember(self, content, importance):
        """判断是否应该记住这条消息"""
        # 关键信息必须记住
        if importance in ['critical', 'high']:
            return True
            
        # 包含关键内容的记住
        key_patterns = [
            'uuid', '密码', '密钥', 'token', 'key',
            '配置完成', '部署成功', '安装完成',
            'http://', 'https://', 'localhost:',
            '错误', '失败', '无法', 'error', 'fail',
            '✅', '❌', '⚠️', '🔴'
        ]
        
        content_lower = content.lower()
        return any(p in content_lower for p in key_patterns)
        
    def _extract_tags(self, content):
        """自动提取标签"""
        tags = []
        
        # 技术关键词
        tech_keywords = {
            'docker': 'container',
            'nginx': 'web',
            'xray': 'proxy',
            'clash': 'proxy',
            'openclaw': 'ai',
            'python': 'dev',
            'linux': 'os',
            'voice': 'audio',
            '数据库': 'database',
            '备份': 'backup'
        }
        
        content_lower = content.lower()
        for keyword, tag in tech_keywords.items():
            if keyword in content_lower:
                tags.append(tag)
                
        # 状态标签
        if '✅' in content or '完成' in content:
            tags.append('completed')
        if '❌' in content or '错误' in content:
            tags.append('error')
        if '配置' in content:
            tags.append('config')
            
        return list(set(tags))  # 去重
        
    def recall(self, query, limit=5):
        """快速回忆
        
        Args:
            query: 查询关键词
            limit: 返回数量
        """
        if not self.hpms:
            return []
            
        results = self.hpms.recall_memory(query, limit)
        
        # 格式化输出
        formatted = []
        for r in results:
            formatted.append({
                'content': r['content'][:200] + '...' if len(r['content']) > 200 else r['content'],
                'category': r['category'],
                'tags': json.loads(r['tags']) if r['tags'] else [],
                'timestamp': r['timestamp'],
                'relevance': r['importance_score']
            })
            
        return formatted
        
    def get_context_summary(self, hours=24):
        """获取上下文摘要"""
        if not self.hpms:
            return "记忆系统未启用"
            
        # 获取近期记忆
        recent = self.hpms.get_recent_memories(hours)
        
        if not recent:
            return "近期无重要记忆"
            
        # 按类别分组
        by_category = {}
        for r in recent:
            cat = r['category']
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(r['content'][:100])
            
        # 生成摘要
        summary = []
        if 'critical' in by_category:
            summary.append(f"🔴 关键信息: {len(by_category['critical'])} 条")
        if 'high' in by_category:
            summary.append(f"🟡 重要信息: {len(by_category['high'])} 条")
        if 'normal' in by_category:
            summary.append(f"🟢 一般信息: {len(by_category['normal'])} 条")
            
        return '\n'.join(summary)
        
    def optimize_session(self):
        """优化当前会话"""
        if not self.hpms or not self.hpms.context_optimizer:
            return None
            
        # 获取优化器状态
        stats = self.hpms.context_optimizer.get_stats()
        
        # 如果超过阈值，触发优化
        if stats['percent'] > 80:
            optimized = self.hpms.context_optimizer.get_optimized_context()
            return {
                'original_tokens': stats.get('tokens', 0),
                'optimized_count': len(optimized),
                'status': 'compressed' if stats['percent'] > 90 else 'normal'
            }
            
        return {'status': 'optimal', 'usage': stats['percent']}
        
    def backup(self):
        """手动触发备份"""
        if not self.hpms:
            return None
            
        backup_path = self.hpms.backup_now()
        return backup_path
        
    def get_status(self):
        """获取系统状态"""
        if not self.hpms:
            return {"status": "unavailable"}
            
        stats = self.hpms.get_stats()
        
        return {
            "status": "running",
            "ssd_location": "~/.cache/openclaw-memory (NVMe SSD)",
            "hdd_backup": "~/.openclaw/memory",
            "total_memories": stats['total_memories'],
            "category_distribution": stats.get('category_distribution', {}),
            "ssd_db_size": f"{stats.get('db_size_ssd', 0) / 1024:.1f} KB",
            "reads": stats['reads'],
            "writes": stats['writes'],
            "syncs": stats['syncs']
        }

# 全局桥接器实例
_bridge_instance = None

def get_memory_bridge():
    """获取记忆桥接器单例"""
    global _bridge_instance
    if _bridge_instance is None:
        _bridge_instance = OpenClawMemoryBridge()
    return _bridge_instance

# 便捷函数
def remember(content, importance='normal'):
    """记住内容"""
    bridge = get_memory_bridge()
    bridge.on_message('assistant', content, importance)
    
def recall(query, limit=5):
    """回忆内容"""
    bridge = get_memory_bridge()
    return bridge.recall(query, limit)

def context_summary():
    """获取上下文摘要"""
    bridge = get_memory_bridge()
    return bridge.get_context_summary()

# 命令行接口
def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='OpenClaw 记忆系统')
    parser.add_argument('action', choices=['status', 'recall', 'backup', 'summary'],
                       help='操作')
    parser.add_argument('--query', '-q', help='查询关键词')
    parser.add_argument('--content', '-c', help='要记忆的内容')
    parser.add_argument('--importance', '-i', default='normal',
                       choices=['critical', 'high', 'normal', 'low'])
    
    args = parser.parse_args()
    
    bridge = get_memory_bridge()
    
    if args.action == 'status':
        status = bridge.get_status()
        print(json.dumps(status, indent=2, ensure_ascii=False))
        
    elif args.action == 'recall':
        if not args.query:
            print("❌ 请提供 --query 参数")
            sys.exit(1)
        results = bridge.recall(args.query)
        print(json.dumps(results, indent=2, ensure_ascii=False))
        
    elif args.action == 'backup':
        path = bridge.backup()
        if path:
            print(f"✅ 备份完成: {path}")
        else:
            print("❌ 备份失败")
            
    elif args.action == 'summary':
        print(bridge.get_context_summary())

if __name__ == '__main__':
    main()
