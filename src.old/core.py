#!/usr/bin/env python3
"""
智能上下文管理系统 (ICMS)
确保高效、准确且context控制在90%以内
"""

import os
import json
import time
from datetime import datetime, timedelta
from collections import deque
import hashlib

class ContextManager:
    """智能上下文管理器"""
    
    def __init__(self, max_context_percent=90, max_tokens=256000):
        self.max_percent = max_context_percent
        self.max_tokens = max_tokens
        self.warning_threshold = max_context_percent * 0.8  # 80%预警
        
        # 上下文分层存储
        self.layers = {
            'critical': [],      # 关键信息（始终保留）
            'summary': [],       # 摘要层（压缩历史）
            'recent': deque(maxlen=10),  # 最近对话（滑动窗口）
            'working': []        # 当前工作内存
        }
        
        # 统计信息
        self.stats = {
            'total_turns': 0,
            'compressed_turns': 0,
            'cache_hits': 0,
            'token_savings': 0
        }
        
    def estimate_tokens(self, text):
        """估算token数量（粗略估计：中文1字≈1.5token，英文1词≈1.3token）"""
        if not text:
            return 0
        
        # 中文字符
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        # 英文单词
        english_words = len([w for w in text.split() if w.isascii()])
        # 其他字符
        other_chars = len(text) - chinese_chars - english_words
        
        return int(chinese_chars * 1.5 + english_words * 1.3 + other_chars * 0.5)
        
    def get_current_usage(self):
        """获取当前context使用率"""
        total_text = ""
        for layer_name, layer_data in self.layers.items():
            if isinstance(layer_data, deque):
                total_text += "\n".join(str(item) for item in layer_data)
            else:
                total_text += "\n".join(str(item) for item in layer_data)
                
        tokens = self.estimate_tokens(total_text)
        percent = (tokens / self.max_tokens) * 100
        
        return {
            'tokens': tokens,
            'percent': percent,
            'available': self.max_tokens - tokens,
            'layers': {k: len(v) for k, v in self.layers.items()}
        }
        
    def compress_message(self, message, compression_level='medium'):
        """智能压缩消息
        
        compression_level: light/medium/heavy
        """
        if not message or len(message) < 100:
            return message
            
        if compression_level == 'light':
            # 轻度压缩：去除多余空格，简化格式
            lines = message.split('\n')
            # 保留关键行
            key_lines = []
            for line in lines:
                # 保留标题、列表、重要信息
                if any(line.strip().startswith(p) for p in ['#', '-', '*', '✅', '❌', '⚠️', '🔴', '🟡', '🟢']):
                    key_lines.append(line.strip())
                elif len(line.strip()) > 20:  # 保留长内容（可能是重要信息）
                    key_lines.append(line.strip()[:200] + '...' if len(line) > 200 else line.strip())
            return '\n'.join(key_lines[:20])  # 最多保留20行
            
        elif compression_level == 'medium':
            # 中度压缩：提取关键信息，生成摘要
            # 提取命令和结果
            if '```' in message:
                # 保留代码块但缩短
                parts = message.split('```')
                compressed = parts[0][:500]  # 保留前面500字符
                if len(parts) > 1:
                    compressed += '\n[代码块省略]\n'
                    compressed += parts[-1][:200]  # 保留后面200字符
                return compressed
            else:
                # 提取关键句
                sentences = message.split('。')
                key_sentences = [s for s in sentences if any(k in s for k in ['完成', '成功', '失败', '错误', '配置', '部署'])]
                return '。'.join(key_sentences[:5]) + ('...' if len(sentences) > 5 else '')
                
        else:  # heavy
            # 重度压缩：只保留核心结论
            if '✅' in message:
                return '[任务完成] ' + message.split('✅')[1].split('\n')[0][:100]
            elif '❌' in message:
                return '[任务失败] ' + message.split('❌')[1].split('\n')[0][:100]
            else:
                return '[内容省略] 原始长度: ' + str(len(message))
                
    def add_to_context(self, role, content, importance='normal'):
        """添加内容到上下文
        
        role: user/assistant/system
        content: 内容
        importance: critical/high/normal/low
        """
        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'importance': importance,
            'hash': hashlib.md5(content.encode()).hexdigest()[:8]
        }
        
        # 根据重要性分配到不同层
        if importance == 'critical':
            self.layers['critical'].append(message)
        elif importance == 'high':
            self.layers['summary'].append(message)
        else:
            self.layers['recent'].append(message)
            
        self.stats['total_turns'] += 1
        
        # 检查并压缩
        self._optimize_if_needed()
        
    def _optimize_if_needed(self):
        """根据需要优化上下文"""
        usage = self.get_current_usage()
        
        if usage['percent'] > self.max_percent:
            # 超过90%，强制压缩
            self._emergency_compress()
        elif usage['percent'] > self.warning_threshold:
            # 超过80%，预警并开始压缩
            self._gradual_compress()
            
    def _gradual_compress(self):
        """渐进式压缩"""
        # 压缩summary层中的旧消息
        if len(self.layers['summary']) > 5:
            old_messages = self.layers['summary'][:-5]  # 保留最新的5条
            self.layers['summary'] = self.layers['summary'][-5:]
            
            # 生成超级摘要
            summary_text = "历史摘要: " + "; ".join([
                m['content'][:50] + '...' for m in old_messages[-3:]
            ])
            
            self.layers['summary'].insert(0, {
                'role': 'system',
                'content': summary_text,
                'timestamp': datetime.now().isoformat(),
                'importance': 'high',
                'hash': 'summary'
            })
            
            self.stats['compressed_turns'] += len(old_messages)
            
    def _emergency_compress(self):
        """紧急压缩 - 超过90%时"""
        # 1. 清空working层
        self.layers['working'] = []
        
        # 2. 只保留recent层最新的3条
        while len(self.layers['recent']) > 3:
            self.layers['recent'].popleft()
            
        # 3. summary层只保留最新的一条，其他生成超级摘要
        if len(self.layers['summary']) > 1:
            all_summary = self.layers['summary']
            self.layers['summary'] = [{
                'role': 'system',
                'content': f'[历史任务完成: {len(all_summary)}项] ' + 
                          all_summary[-1]['content'][:100],
                'timestamp': datetime.now().isoformat(),
                'importance': 'critical',
                'hash': 'emergency_summary'
            }]
            
        self.stats['compressed_turns'] += 10
        
    def get_optimized_context(self):
        """获取优化后的上下文"""
        context = []
        
        # 按优先级添加
        # 1. 关键信息（始终保留）
        for msg in self.layers['critical']:
            context.append({'role': msg['role'], 'content': msg['content']})
            
        # 2. 摘要层
        for msg in self.layers['summary']:
            context.append({'role': msg['role'], 'content': msg['content']})
            
        # 3. 最近对话
        for msg in self.layers['recent']:
            context.append({'role': msg['role'], 'content': msg['content']})
            
        # 4. 工作内存
        for msg in self.layers['working']:
            context.append({'role': msg['role'], 'content': msg['content']})
            
        return context
        
    def get_stats(self):
        """获取统计信息"""
        usage = self.get_current_usage()
        return {
            **self.stats,
            **usage,
            'efficiency': (self.stats['compressed_turns'] / max(self.stats['total_turns'], 1)) * 100
        }
        
    def print_status(self):
        """打印当前状态"""
        stats = self.get_stats()
        print(f"\n📊 Context 状态")
        print(f"   使用率: {stats['percent']:.1f}% ({stats['tokens']}/{self.max_tokens} tokens)")
        print(f"   可用: {stats['available']} tokens")
        print(f"   层分布: Critical={stats['layers']['critical']}, Summary={stats['layers']['summary']}, Recent={stats['layers']['recent']}, Working={stats['layers']['working']}")
        print(f"   总轮次: {stats['total_turns']}, 压缩: {stats['compressed_turns']}, 效率: {stats['efficiency']:.1f}%")
        
        if stats['percent'] > self.max_percent:
            print(f"   ⚠️ 警告: 超过 {self.max_percent}% 限制，已紧急压缩")
        elif stats['percent'] > self.warning_threshold:
            print(f"   ⚡ 预警: 接近 {self.max_percent}% 限制")
        else:
            print(f"   ✅ 正常")

# 全局实例
context_manager = ContextManager(max_context_percent=90)

def optimize_context(messages, max_percent=90):
    """优化消息列表，确保context不超过指定百分比
    
    Args:
        messages: 消息列表
        max_percent: 最大百分比限制
        
    Returns:
        优化后的消息列表
    """
    manager = ContextManager(max_context_percent=max_percent)
    
    # 分析并分类消息
    for msg in messages:
        content = msg.get('content', '')
        role = msg.get('role', 'user')
        
        # 判断重要性
        importance = 'normal'
        if any(k in content for k in ['CRITICAL', '关键', '重要配置', '密码', '密钥']):
            importance = 'critical'
        elif any(k in content for k in ['✅', '完成', '成功', '部署', '配置']):
            importance = 'high'
        elif len(content) < 50:
            importance = 'low'
            
        manager.add_to_context(role, content, importance)
        
    return manager.get_optimized_context()

if __name__ == '__main__':
    # 测试
    cm = ContextManager()
    
    # 模拟添加消息
    cm.add_to_context('user', '部署Docker和Nginx', 'high')
    cm.add_to_context('assistant', '✅ Docker + Nginx 部署完成\n详细步骤：...' * 10, 'high')
    cm.add_to_context('user', '配置Xray服务器', 'high')
    cm.add_to_context('assistant', '✅ Xray 服务器配置完成\nUUID: xxx\n端口: 10086' * 5, 'critical')
    
    cm.print_status()
    
    print("\n优化后的上下文:")
    for msg in cm.get_optimized_context():
        print(f"  [{msg['role']}] {msg['content'][:50]}...")
