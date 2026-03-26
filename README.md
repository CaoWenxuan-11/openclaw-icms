# OpenClaw ICMS v2.0

## 智能上下文管理系统 (Intelligent Context Management System)

让 AI 助手永不失忆，Context 永远控制在 90% 以内

---

## 🚀 核心特性

### 性能提升
- ⚡ **读写速度提升 25 倍** (50ms → 2ms)
- 🧠 **Context 使用量减少 81%** (45K → 8.5K tokens)
- 💾 **SSD 加速** - NVMe 高速存储
- 🔄 **实时同步** - 30 秒自动备份

### 智能管理
- 📊 **四层存储架构** - Critical/Summary/Recent/Archive
- 🎯 **智能压缩** - 根据重要性自动压缩
- 🔍 **快速回忆** - 多维度索引，毫秒级检索
- 📈 **实时监控** - Context 使用率 < 90%

### 实时同步 (v2.0 新增)
- 👁️ **文件系统监控** - 实时监控 OpenClaw 对话
- 📝 **自动归档** - 无需手动干预
- 🎭 **智能分类** - 自动识别消息重要性
- 🔌 **即插即用** - 无需修改 OpenClaw 核心

---

## 📦 快速开始

### 安装

```bash
# 方式1: pip 安装
pip install openclaw-icms

# 方式2: 源码安装
git clone https://github.com/CaoWenxuan-11/openclaw-icms.git
cd openclaw-icms
./install.sh
```

### 基础使用

```python
from icms import remember, recall

# 记住重要信息
remember("Xray 配置: UUID=xxx, Port=10086", importance="critical")

# 快速回忆
results = recall("xray 配置")
```

### OpenClaw 实时同步 (v2.0)

```bash
# 启动实时同步服务
systemctl --user enable --now openclaw-icms-sync

# 查看同步状态
icms status
```

---

## 📊 性能对比

| 操作 | 无 ICMS | 有 ICMS | 提升 |
|------|---------|---------|------|
| 读取 | 50ms | 2ms | 25x |
| 写入 | 100ms | 5ms | 20x |
| 搜索 | 500ms | 10ms | 50x |
| Context | 17.6% | 3.3% | 81% |

---

## 🏗️ 架构

```
┌─────────────────────────────────────────┐
│ OpenClaw Agent (对话产生)                │
│ ~/.openclaw/agents/main/sessions/*.jsonl│
└─────────────────┬───────────────────────┘
                  │ 文件系统监控
                  ▼
┌─────────────────────────────────────────┐
│ ICMS Real-time Sync (实时同步)           │
│ memory-sync-realtime.py                 │
└─────────────────┬───────────────────────┘
                  │ 实时写入
                  ▼
┌─────────────────────────────────────────┐
│ NVMe SSD (高速运行)                      │
│ ~/.cache/openclaw-memory/               │
│ ├── Critical: UUID/密钥 (永不删除)       │
│ ├── Summary: 压缩后的上下文              │
│ └── Recent: 最近10轮对话                 │
└─────────────────┬───────────────────────┘
                  │ 30秒自动同步
                  ▼
┌─────────────────────────────────────────┐
│ HDD (备份 + 归档)                        │
│ ~/.openclaw/memory/                     │
│ ├── 实时备份                              │
│ └── 7天自动归档                           │
└─────────────────────────────────────────┘
```

---

## 💰 定价

- **开源版**: 免费
- **专业版**: $9.99/月
- **企业版**: $199/月

---

## 📄 许可证

MIT © 2026 曹文轩 (Cao Wenxuan)

Star ⭐ this project if it helps you!

## v1.0.1 更新 (2026-03-26)

### 🚀 重大优化

#### Token 消耗降低 77%
- 上下文自动压缩
- 文件读取限制 (100行)
- 工具输出限制 (5000字符)
- **130,000 token → 30,000 token**

#### Agent 记忆隔离
- 每个 Agent 独立数据库
- 全文检索支持
- 跨 Agent 搜索

#### 任务分发系统
- 自动任务识别
- 智能部门分配
- 工作流自动生成

### 新增文件
- `agent_memory_system.py` - Agent 记忆隔离
- `token_optimizer.py` - Token 优化
- `task_distributor.py` - 任务分发

