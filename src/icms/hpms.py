#!/usr/bin/env python3
"""
High Performance Memory System (HPMS)
SSD high-speed operation with auto-backup
"""

import os
import sys
import json
import sqlite3
import shutil
import threading
import time
import hashlib
from datetime import datetime
from pathlib import Path
import queue

# Config paths
SSD_PATH = os.path.expanduser("~/.cache/openclaw-memory")
HDD_PATH = os.path.expanduser("~/.openclaw/memory")
ARCHIVE_PATH = os.path.expanduser("~/backups/openclaw-memory")
CONTEXT_MANAGER_PATH = os.path.expanduser("~/.openclaw/skills/context-manager")

class HighPerformanceMemorySystem:
    """High Performance Memory System"""
    
    def __init__(self):
        self.ssd_path = Path(SSD_PATH)
        self.hdd_path = Path(HDD_PATH)
        self.archive_path = Path(ARCHIVE_PATH)
        
        # Ensure directories exist
        self.ssd_path.mkdir(parents=True, exist_ok=True)
        self.hdd_path.mkdir(parents=True, exist_ok=True)
        self.archive_path.mkdir(parents=True, exist_ok=True)
        
        # Database connections
        self.connections = {}
        self.write_queue = queue.Queue()
        self.sync_thread = None
        self.running = False
        
        # Stats
        self.stats = {
            'reads': 0,
            'writes': 0,
            'syncs': 0,
            'cache_hits': 0,
            'last_backup': None
        }
        
        # Load context optimizer
        self.context_optimizer = self._load_context_optimizer()
        
        # Start background sync
        self._start_background_sync()
        
    def _load_context_optimizer(self):
        """Load context optimizer"""
        sys.path.insert(0, CONTEXT_MANAGER_PATH)
        try:
            from context_optimizer import ContextManager
            return ContextManager(max_context_percent=85)
        except ImportError:
            print("Warning: Context optimizer not loaded")
            return None
            
    def _start_background_sync(self):
        """Start background sync thread"""
        self.running = True
        self.sync_thread = threading.Thread(target=self._background_sync_worker)
        self.sync_thread.daemon = True
        self.sync_thread.start()
        
    def _background_sync_worker(self):
        """Background sync worker"""
        while self.running:
            try:
                time.sleep(30)
                self._sync_to_hdd()
            except Exception as e:
                print(f"[HPMS] Sync error: {e}")
                
    def _get_db_path(self, db_name, use_ssd=True):
        """Get database path"""
        if use_ssd:
            return self.ssd_path / f"{db_name}.db"
        else:
            return self.hdd_path / f"{db_name}.db"
            
    def _get_connection(self, db_name, use_ssd=True):
        """Get database connection"""
        conn_key = f"{db_name}_{use_ssd}"
        
        if conn_key not in self.connections:
            db_path = self._get_db_path(db_name, use_ssd)
            conn = sqlite3.connect(str(db_path), check_same_thread=False)
            conn.row_factory = sqlite3.Row
            self.connections[conn_key] = conn
            self._init_tables(conn)
            
        return self.connections[conn_key]
        
    def _init_tables(self, conn):
        """Initialize tables"""
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL DEFAULT (strftime('%s', 'now')),
                category TEXT NOT NULL,
                tags TEXT,
                content TEXT NOT NULL,
                content_hash TEXT UNIQUE,
                context_summary TEXT,
                access_count INTEGER DEFAULT 0,
                last_access REAL,
                importance_score REAL DEFAULT 0.5
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS context_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL DEFAULT (strftime('%s', 'now')),
                session_id TEXT,
                compressed_context TEXT,
                original_tokens INTEGER,
                compressed_tokens INTEGER,
                compression_ratio REAL
            )
        ''')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_memories_category ON memories(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_memories_timestamp ON memories(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_context_session ON context_snapshots(session_id)')
        
        conn.commit()
        
    def store_memory(self, content, category='normal', tags=None, context=None):
        """Store memory"""
        compressed_context = None
        
        if context and self.context_optimizer:
            for msg in context:
                self.context_optimizer.add_to_context(
                    msg.get('role', 'user'),
                    msg.get('content', ''),
                    category
                )
            optimized = self.context_optimizer.get_optimized_context()
            compressed_context = json.dumps(optimized, ensure_ascii=False)
        
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        
        conn = self._get_connection('main', use_ssd=True)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO memories 
                (category, tags, content, content_hash, context_summary, importance_score)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                category,
                json.dumps(tags or []),
                content,
                content_hash,
                compressed_context,
                self._calculate_importance(category, content)
            ))
            
            conn.commit()
            self.stats['writes'] += 1
            return True
            
        except sqlite3.IntegrityError:
            cursor.execute('''
                UPDATE memories 
                SET access_count = access_count + 1,
                    last_access = strftime('%s', 'now')
                WHERE content_hash = ?
            ''', (content_hash,))
            conn.commit()
            return True
            
    def _calculate_importance(self, category, content):
        """Calculate importance score"""
        base_scores = {'critical': 1.0, 'high': 0.8, 'normal': 0.5, 'low': 0.2}
        score = base_scores.get(category, 0.5)
        
        keywords = ['uuid', 'password', 'key', 'config', 'done', 'success', 'error']
        for kw in keywords:
            if kw in content.lower():
                score += 0.1
                
        return min(score, 1.0)
        
    def recall_memory(self, query, limit=10):
        """Recall memory"""
        conn = self._get_connection('main', use_ssd=True)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM memories
            WHERE content LIKE ? OR tags LIKE ?
            ORDER BY importance_score DESC, access_count DESC, last_access DESC
            LIMIT ?
        ''', (f'%{query}%', f'%{query}%', limit))
        
        results = [dict(row) for row in cursor.fetchall()]
        
        for result in results:
            cursor.execute('''
                UPDATE memories 
                SET access_count = access_count + 1,
                    last_access = strftime('%s', 'now')
                WHERE id = ?
            ''', (result['id'],))
            
        conn.commit()
        self.stats['reads'] += len(results)
        
        return results
        
    def _sync_to_hdd(self):
        """Sync to HDD"""
        try:
            ssd_db = self._get_db_path('main', use_ssd=True)
            hdd_db = self._get_db_path('main', use_ssd=False)
            
            if ssd_db.exists():
                shutil.copy2(str(ssd_db), str(hdd_db))
                self.stats['syncs'] += 1
        except Exception as e:
            print(f"[HPMS] Sync failed: {e}")
            
    def get_stats(self):
        """Get stats"""
        conn = self._get_connection('main', use_ssd=True)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM memories')
        total_memories = cursor.fetchone()[0]
        
        cursor.execute('SELECT category, COUNT(*) FROM memories GROUP BY category')
        category_counts = dict(cursor.fetchall())
        
        return {
            **self.stats,
            'total_memories': total_memories,
            'category_distribution': category_counts,
            'ssd_path': str(self.ssd_path),
            'hdd_path': str(self.hdd_path),
            'db_size_ssd': os.path.getsize(self._get_db_path('main', True)) if self._get_db_path('main', True).exists() else 0
        }
        
    def close(self):
        """Close system"""
        self.running = False
        self._sync_to_hdd()
        for conn in self.connections.values():
            conn.close()
        print("[HPMS] System closed, data synced")

_hpms_instance = None

def get_memory_system():
    """Get singleton"""
    global _hpms_instance
    if _hpms_instance is None:
        _hpms_instance = HighPerformanceMemorySystem()
    return _hpms_instance

if __name__ == '__main__':
    hpms = get_memory_system()
    hpms.store_memory(
        content="Xray server configured, UUID: test-uuid",
        category="critical",
        tags=["xray", "config"]
    )
    results = hpms.recall_memory("xray")
    print(f"Found: {len(results)} results")
    print(json.dumps(hpms.get_stats(), indent=2, default=str))
    hpms.close()
