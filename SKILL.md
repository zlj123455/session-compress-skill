---
name: session-compress
description: 自动压缩 CoPaw session 文件，防止 token 超限错误
metadata: { "copaw": { "emoji": "🗜️" } }
---

# Session 压缩技能

自动压缩 CoPaw session 文件，防止对话历史超过 token 限制（131,072 tokens）导致 `BadRequestError` 错误。

## 🎯 功能特性

- **智能压缩**：保留最近 N 轮完整对话，旧历史压缩为摘要
- **安全备份**：压缩前自动创建备份，失败自动恢复
- **自动触发**：heartbeat 期间自动检查并压缩
- **可配置**：支持自定义阈值、保留轮数、备份策略

## 📦 安装

### 全局安装（推荐）
```bash
npx skills add zhaolongjie/session-compress -g -y
```

### 本地安装
```bash
# 克隆或复制 skill 到 active_skills 目录
cp -r session-compress-skill C:\Users\zhaolongjie\.copaw\active_skills\session-compress
```

## 🚀 快速使用

### 手动压缩
```bash
# 检查模式（不修改文件）
python compress_session.py --check

# 正常模式（自动压缩超限文件）
python compress_session.py

# 强制压缩（测试用）
python compress_session.py --force
```

### 自动触发
在 heartbeat 期间自动检查，当满足以下任一条件时触发压缩：
1. Session 文件大小 > 500KB
2. 估算 token 使用量 > 90,000（131,072 的 70%）
3. 距离上次压缩 > 24 小时且对话轮数 > 50

## ⚙️ 配置参数

编辑 `compress_session.py` 开头的配置部分：

```python
KEEP_LAST = 20                    # 保留最近的对话轮数
TOKEN_THRESHOLD = 100000          # 触发压缩的 token 阈值
BACKUP_ENABLED = True             # 是否创建备份
BACKUP_MAX_COUNT = 10             # 保留的最大备份数量
SESSION_DIR = "~/.copaw/sessions" # Session 目录
```

## 📋 命令参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `--check` | 检查模式，只显示信息不修改文件 | `python compress_session.py --check` |
| `--force` | 强制压缩，即使未超限 | `python compress_session.py --force` |
| `--help` | 显示帮助信息 | `python compress_session.py --help` |

## 🔧 集成到 Heartbeat

### 1. 更新 AGENTS.md
在 heartbeat 部分添加：

```markdown
### 🗜️ Session 压缩（Heartbeat 期间）
当对话历史接近 token 限制时，利用 heartbeat 自动压缩 session 文件：

**触发条件**：
1. Session 文件大小 > 500KB
2. 估算 token 使用量 > 90,000
3. 距离上次压缩 > 24 小时且对话轮数 > 50

**执行命令**：
```bash
cd ~/.copaw
python compress_session.py
```
```

### 2. 更新 HEARTBEAT.md
添加检查任务：

```markdown
## 🔍 Session 压缩检查
- 检查 session 文件大小
- 如果超过阈值，运行：`python compress_session.py`
- 记录压缩日志到 memory 目录
```

## 📊 压缩效果

| 指标 | 压缩前 | 压缩后 | 改善 |
|------|--------|--------|------|
| 文件大小 | ~450 KB | ~50 KB | 节省 88% |
| 对话轮数 | 142 轮 | 20 轮 | 保留最近 20 轮 |
| Token 估算 | ~30,000 | ~4,200 | 减少 86% |

## 🔒 安全机制

### 备份策略
- **自动备份**：每次压缩前创建时间戳备份
- **备份位置**：`sessions/backups/`
- **保留数量**：最近 10 个备份
- **自动清理**：删除过期备份

### 恢复方法
```bash
# 列出所有备份
dir sessions\backups\

# 恢复最新备份
copy sessions\backups\default_*.backup_* sessions\default_*.json
```

## 🐛 故障排除

### 脚本运行无输出
- 检查 Python 环境：`python --version`
- 检查 session 目录是否存在
- 尝试添加 `--help` 参数

### 压缩后丢失上下文
- 调整 `KEEP_LAST` 值（增加保留轮数）
- 检查备份目录，可手动恢复
- 优化摘要算法（编辑 `generate_summary` 函数）

### Token 估算不准确
- 当前算法：中文 2 字符/token，英文 4 字符/token
- 这是粗略估算，实际值可能略有差异
- 可根据实际情况调整 `TOKEN_THRESHOLD`

## 📁 文件结构

```
session-compress/
├── SKILL.md                      # 本文件
├── compress_session.py           # 主压缩脚本
├── README.md                     # 详细说明
├── examples/
│   ├── heartbeat_config.md       # Heartbeat 配置示例
│   └── agents_config.md          # AGENTS.md 配置示例
└── tests/
    └── test_compress.py          # 测试脚本
```

## 🧪 测试

### 单元测试
```bash
# 运行测试脚本
python tests/test_compress.py
```

### 手动测试
```bash
# 1. 检查当前 session 状态
python compress_session.py --check

# 2. 执行压缩
python compress_session.py

# 3. 验证结果
python -c "import json; d=json.load(open('sessions/default_*.json')); print('Rounds:', len(d['agent']['memory']['content']))"
```

## 📈 监控建议

1. **定期检查备份**：`sessions/backups/` 目录
2. **监控 token 使用**：脚本会打印估算值
3. **查看压缩摘要**：session 中的 `_compressed_summary` 字段
4. **调整阈值**：根据实际使用情况调整参数

## 🆘 紧急恢复

如果压缩导致问题，可手动恢复备份：

```powershell
# Windows
cd C:\Users\zhaolongjie\.copaw
dir sessions\backups\
copy sessions\backups\default_*.backup_* sessions\default_*.json

# Linux/Mac
cd ~/.copaw
ls sessions/backups/
cp sessions/backups/default_*.backup_* sessions/default_*.json
```

## 📚 技术细节

### Token 估算算法
- 英文：1 token ≈ 4 字符
- 中文：1 token ≈ 2 字符
- 基于字符数粗略估算

### 压缩策略
1. **关键消息提取**：保留用户消息和包含代码/命令/错误的助手消息
2. **摘要生成**：提取主题、决策、代码片段
3. **历史替换**：用"摘要 + 近期 N 轮对话"替换完整历史
4. **元数据保留**：记录压缩时间、原始长度等

## 🤝 贡献

欢迎提交 issue 和 pull request！

### 改进建议
- 更智能的摘要算法
- 支持自定义摘要模板
- 添加压缩日志分析
- 支持多种备份策略

## 📄 许可证

MIT License

---

## 更新日志
- **v1.0.0** (2026-03-09): 初始版本，实现基本压缩功能
  - 智能摘要生成
  - 安全备份机制
  - Heartbeat 集成
  - 可配置参数

---

*维护者：杰仔*
*最后更新：2026-03-09*
