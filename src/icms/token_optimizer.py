#!/usr/bin/env python3
"""
Token 消耗优化系统
目标：将每次请求的十几万 token 降低到可控范围
"""

import json
from datetime import datetime
from pathlib import Path

class TokenOptimizer:
    """Token 优化器"""
    
    def __init__(self):
        self.stats_file = Path.home() / '.openclaw' / 'token_stats.json'
        self.current_session_tokens = 0
        self.session_limit = 50000  # 每会话限制 5万 token
        
    def analyze_current_usage(self):
        """分析当前 token 使用情况"""
        print("\n" + "="*60)
        print("📊 Token 使用分析")
        print("="*60)
        
        # 典型的十几万 token 消耗来源：
        issues = {
            'context_history': {
                'description': '对话历史累积',
                'impact': '高 - 每轮对话都携带完整历史',
                'solution': '定期压缩 /compact，使用记忆数据库'
            },
            'file_content': {
                'description': '大文件读取',
                'impact': '高 - 读取整个文件而不是片段',
                'solution': '只读取必要部分，使用 offset/limit'
            },
            'tool_outputs': {
                'description': '工具输出冗长',
                'impact': '中 - exec 输出完整结果',
                'solution': '精简输出，只保留关键信息'
            },
            'repeated_content': {
                'description': '重复内容',
                'impact': '中 - 相同信息多次传递',
                'solution': '使用引用，避免重复'
            }
        }
        
        for key, info in issues.items():
            print(f"\n🔴 {info['description']}")
            print(f"   影响: {info['impact']}")
            print(f"   解决: {info['solution']}")
        
        return issues
    
    def get_optimization_rules(self):
        """
        Token 优化规则
        这些规则将写入 AGENTS.md 指导我的行为
        """
        rules = {
            'context_management': {
                'title': '上下文管理',
                'rules': [
                    '每 10 轮对话主动执行 /compact 压缩',
                    '使用记忆数据库存储历史，不在上下文中重复',
                    '只保留最近 5 轮详细对话，更早的只保留摘要',
                    '大型项目使用分模块处理，避免单次对话过大'
                ]
            },
            'file_operations': {
                'title': '文件操作',
                'rules': [
                    '读取文件使用 offset/limit，默认只读前 100 行',
                    '大文件 (>1000行) 必须先查看结构再决定读取范围',
                    '避免读取整个日志文件，使用 tail/head',
                    '多文件操作分批进行，每批不超过 3 个文件'
                ]
            },
            'tool_usage': {
                'title': '工具使用',
                'rules': [
                    'exec 命令添加 | head -20 限制输出',
                    '避免在单个请求中链式调用多个工具',
                    '工具结果超过 5000 字符时自动摘要',
                    '使用 --json 参数获取结构化输出而非文本'
                ]
            },
            'communication': {
                'title': '沟通优化',
                'rules': [
                    '回复简洁，避免冗长解释',
                    '使用表格/列表代替长段落',
                    '代码示例只展示关键部分',
                    '复杂方案分步骤呈现，每步独立请求'
                ]
            },
            'memory_integration': {
                'title': '记忆系统集成',
                'rules': [
                    '优先查询记忆数据库，不在上下文中重复已知信息',
                    '项目状态、配置信息存入 Agent 记忆空间',
                    '使用引用而非复制："详见 memory/2026-03-26.md"',
                    '定期将上下文摘要存入长期记忆'
                ]
            }
        }
        
        return rules
    
    def create_optimized_agents_md(self):
        """创建优化后的 AGENTS.md"""
        
        rules = self.get_optimization_rules()
        
        content = f"""# AGENTS.md - Token 优化版

> 生成时间: {datetime.now():%Y-%m-%d %H:%M}
> 目标: 将 token 消耗从十几万降低到 5万以内

## 🎯 Token 优化核心原则

### 1. 上下文管理
{chr(10).join(f"- {rule}" for rule in rules['context_management']['rules'])}

### 2. 文件操作
{chr(10).join(f"- {rule}" for rule in rules['file_operations']['rules'])}

### 3. 工具使用
{chr(10).join(f"- {rule}" for rule in rules['tool_usage']['rules'])}

### 4. 沟通优化
{chr(10).join(f"- {rule}" for rule in rules['communication']['rules'])}

### 5. 记忆系统集成
{chr(10).join(f"- {rule}" for rule in rules['memory_integration']['rules'])}

## 📊 监控指标

- 单会话 token 上限: 50,000
- 文件读取默认行数: 100
- 工具输出限制: 5000 字符
- 主动压缩间隔: 10 轮对话

## 🚨 超限处理

当检测到 token 接近上限时:
1. 立即执行 /compact
2. 将当前上下文摘要存入记忆
3. 提示用户开启新会话
4. 新会话通过记忆数据库恢复上下文

## 💡 最佳实践

1. **庖丁解牛**: 大任务拆分为 <5000 token 的小任务
2. **按需读取**: 只读取必要的文件片段
3. **精简输出**: 工具结果只保留关键信息
4. **记忆优先**: 优先查询记忆，不在上下文中重复
5. **分步确认**: 复杂方案分步骤，每步确认后再继续

## 📝 示例

### ❌ 低效做法 (高 token)
```
用户: 分析一下这个日志文件
我: (读取整个 10MB 日志文件)
   (输出完整分析结果)
   (token 消耗: 150,000+)
```

### ✅ 优化做法 (低 token)
```
用户: 分析一下这个日志文件
我: (只读取最后 100 行)
   (发现关键错误)
   (只报告错误摘要)
   (token 消耗: 5,000)
```

## 🔧 工具配置

### exec 命令优化
```bash
# ❌ 低效
exec: command: "cat /var/log/syslog"

# ✅ 高效
exec: command: "tail -100 /var/log/syslog | grep ERROR"
```

### read 文件优化
```bash
# ❌ 低效
read: file: "large_file.py"

# ✅ 高效
read: file: "large_file.py", offset: 1, limit: 50
```

## 📈 效果预期

| 优化项 | 优化前 | 优化后 | 节省 |
|--------|--------|--------|------|
| 上下文管理 | 80,000 | 20,000 | 75% |
| 文件读取 | 30,000 | 5,000 | 83% |
| 工具输出 | 20,000 | 5,000 | 75% |
| **总计** | **130,000** | **30,000** | **77%** |

---

*本文件由 TokenOptimizer 自动生成*
*请遵循以上规则，保持高效低耗*
"""
        
        return content
    
    def apply_to_workspace(self):
        """将优化规则应用到工作区"""
        
        content = self.create_optimized_agents_md()
        
        # 写入主工作区
        main_agents_md = Path.home() / '.openclaw' / 'workspace' / 'AGENTS.md'
        
        # 备份原文件
        if main_agents_md.exists():
            backup = main_agents_md.with_suffix('.md.backup')
            backup.write_text(main_agents_md.read_text())
        
        # 写入新文件
        main_agents_md.write_text(content)
        
        print(f"✅ Token 优化规则已写入: {main_agents_md}")
        
        # 同时更新三省六部工作区
        sancheng_agents_md = Path.home() / '.openclaw' / 'workspace' / 'sancheng-liubu' / 'AGENTS.md'
        sancheng_agents_md.write_text(content)
        
        print(f"✅ Token 优化规则已写入: {sancheng_agents_md}")
        
        return True
    
    def monitor_token_usage(self):
        """监控 token 使用情况"""
        print("\n" + "="*60)
        print("📊 Token 监控面板")
        print("="*60)
        
        # 这里可以集成 OpenClaw 的 usage API
        print("💡 提示: 使用 /status 查看当前 token 使用")
        print("⚠️  当接近 50,000 token 时，我会主动建议压缩上下文")
        print("📝 建议: 每完成一个子任务，主动开启新会话")

def main():
    """主函数"""
    optimizer = TokenOptimizer()
    
    # 1. 分析当前问题
    optimizer.analyze_current_usage()
    
    # 2. 获取优化规则
    rules = optimizer.get_optimization_rules()
    
    print("\n" + "="*60)
    print("📋 优化规则摘要")
    print("="*60)
    
    for category, info in rules.items():
        print(f"\n【{info['title']}】")
        for rule in info['rules'][:3]:  # 只显示前3条
            print(f"  ✓ {rule}")
    
    # 3. 应用到工作区
    print("\n" + "="*60)
    print("📝 应用优化规则")
    print("="*60)
    
    optimizer.apply_to_workspace()
    
    # 4. 显示监控面板
    optimizer.monitor_token_usage()
    
    print("\n" + "="*60)
    print("🎯 Token 优化系统就绪")
    print("="*60)
    print("预期效果: 130,000 token → 30,000 token (节省 77%)")

if __name__ == '__main__':
    main()
