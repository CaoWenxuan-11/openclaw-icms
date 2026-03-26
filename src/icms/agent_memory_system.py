#!/usr/bin/env python3
"""
三省六部制 - Agent 记忆隔离系统
每个 Agent 拥有独立的记忆空间 + 快速检索
"""

import os
import sys
import sqlite3
import json
from datetime import datetime
from pathlib import Path

sys.path.insert(0, '/home/nidhogg/.openclaw/skills/memory-system')

class AgentMemorySpace:
    """Agent 独立记忆空间"""
    
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.base_dir = Path.home() / '.openclaw' / 'agents' / agent_id
        self.memory_dir = self.base_dir / 'memory'
        self.ssd_path = Path.home() / '.cache' / 'openclaw-memory' / 'agents' / agent_id
        
        # 创建目录
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.ssd_path.mkdir(parents=True, exist_ok=True)
        
        # 初始化数据库
        self.db_path = self.ssd_path / 'agent_memory.db'
        self._init_db()
    
    def _init_db(self):
        """初始化 Agent 专用数据库"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL DEFAULT (strftime('%s', 'now')),
                category TEXT DEFAULT 'normal',
                tags TEXT,
                content TEXT NOT NULL,
                content_hash TEXT UNIQUE,
                importance_score REAL DEFAULT 0.5,
                access_count INTEGER DEFAULT 0,
                last_access REAL
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_category ON memories(category)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_timestamp ON memories(timestamp)
        ''')
        
        cursor.execute('''
            CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
                content, tags, content=memories, content_rowid=id
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def remember(self, content: str, category: str = 'normal', tags: list = None):
        """存储记忆"""
        import hashlib
        
        content_hash = hashlib.md5(content.encode()).hexdigest()
        tags_str = json.dumps(tags or [])
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO memories 
                (content, category, tags, content_hash, importance_score)
                VALUES (?, ?, ?, ?, ?)
            ''', (content, category, tags_str, content_hash, self._calc_importance(content)))
            
            conn.commit()
            
            # 同步到 FTS
            cursor.execute('''
                INSERT INTO memories_fts (rowid, content, tags)
                VALUES (last_insert_rowid(), ?, ?)
            ''', (content, tags_str))
            conn.commit()
            
        except sqlite3.IntegrityError:
            pass
        finally:
            conn.close()
    
    def recall(self, query: str, limit: int = 5):
        """快速检索记忆"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # 使用 FTS 全文搜索
        cursor.execute('''
            SELECT m.id, m.content, m.category, m.tags, m.importance_score
            FROM memories_fts fts
            JOIN memories m ON fts.rowid = m.id
            WHERE memories_fts MATCH ?
            ORDER BY rank
            LIMIT ?
        ''', (query, limit))
        
        results = cursor.fetchall()
        
        # 更新访问计数
        for row in results:
            cursor.execute('''
                UPDATE memories 
                SET access_count = access_count + 1, last_access = ?
                WHERE id = ?
            ''', (datetime.now().timestamp(), row[0]))
        
        conn.commit()
        conn.close()
        
        return [
            {
                'id': r[0],
                'content': r[1],
                'category': r[2],
                'tags': json.loads(r[3]) if r[3] else [],
                'importance': r[4]
            }
            for r in results
        ]
    
    def _calc_importance(self, content: str) -> float:
        """计算内容重要性"""
        score = 0.5
        
        # 关键词加权
        keywords = {
            '完成': 0.1, '成功': 0.1, '部署': 0.15,
            '错误': 0.2, '失败': 0.2, '异常': 0.2,
            '密码': 0.3, '密钥': 0.3, 'token': 0.3,
            '✅': 0.15, '❌': 0.2, '⚠️': 0.15
        }
        
        for kw, weight in keywords.items():
            if kw in content:
                score += weight
        
        return min(score, 1.0)
    
    def get_stats(self):
        """获取统计信息"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM memories')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT category, COUNT(*) FROM memories GROUP BY category')
        categories = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            'agent_id': self.agent_id,
            'total_memories': total,
            'categories': categories,
            'db_size': self.db_path.stat().st_size if self.db_path.exists() else 0
        }

class AgentMemoryManager:
    """Agent 记忆管理器"""
    
    def __init__(self):
        self.agents = {}
        self.agent_list = [
            'zhongshu', 'menxia', 'shangshu',
            'libu', 'hubu', 'libu2', 'bingbu', 'xingbu', 'gongbu'
        ]
    
    def get_agent_memory(self, agent_id: str) -> AgentMemorySpace:
        """获取 Agent 记忆空间"""
        if agent_id not in self.agents:
            self.agents[agent_id] = AgentMemorySpace(agent_id)
        return self.agents[agent_id]
    
    def broadcast_remember(self, content: str, category: str = 'normal', tags: list = None):
        """向所有 Agent 广播记忆"""
        for agent_id in self.agent_list:
            memory = self.get_agent_memory(agent_id)
            memory.remember(content, category, tags)
    
    def cross_agent_search(self, query: str, limit: int = 3):
        """跨 Agent 搜索"""
        results = {}
        for agent_id in self.agent_list:
            memory = self.get_agent_memory(agent_id)
            agent_results = memory.recall(query, limit)
            if agent_results:
                results[agent_id] = agent_results
        return results
    
    def get_all_stats(self):
        """获取所有 Agent 统计"""
        stats = {}
        for agent_id in self.agent_list:
            memory = self.get_agent_memory(agent_id)
            stats[agent_id] = memory.get_stats()
        return stats

# 全局管理器
_manager = None

def get_memory_manager() -> AgentMemoryManager:
    """获取全局记忆管理器"""
    global _manager
    if _manager is None:
        _manager = AgentMemoryManager()
    return _manager

if __name__ == '__main__':
    # 测试
    manager = get_memory_manager()
    
    # 测试单个 Agent
    gongbu = manager.get_agent_memory('gongbu')
    gongbu.remember('部署了 SwitchDebugger 服务', 'high', ['部署', 'SwitchDebugger'])
    gongbu.remember('配置了 Nginx 反向代理', 'normal', ['配置', 'Nginx'])
    
    print("工部记忆统计:", gongbu.get_stats())
    print("\n检索 '部署':", gongbu.recall('部署'))
    
    # 跨 Agent 搜索
    print("\n跨 Agent 统计:", manager.get_all_stats())
