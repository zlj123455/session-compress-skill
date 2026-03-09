# Session 压缩技能

> 🗜️ 自动压缩 CoPaw session 文件，防止 token 超限错误

## 📖 简介

当 CoPaw 对话历史接近 Claude 模型的 token 限制（131,072 tokens）时，会报错：
```
BadRequestError: This model's maximum context length is 131072 tokens. 
However, you requested 198425 tokens...
```

这个技能自动监控 session 文件大小，智能压缩历史对话，保留关键信息，防止 token 超限。

## 🎯 核心功能

### 1. 智能压缩
- 保留最近 N 轮完整对话（默认 20 轮）
- 旧历史压缩为结构化摘要
- 提取关键主题、决策、代码片段

### 2. 安全备份
- 压缩前自动创建时间戳备份
- 保留最近 10 个备份
- 失败时自动恢复

### 3. 自动触发
- Heartbeat 期间自动检查
- 多条件触发机制
- 无需手动干预

### 4. 可配置
- 自定义 token 阈值
- 调整保留轮数
- 配置备份策略

## 📦 安装

### 方法 1：全局安装（推荐）
```bash
npx skills add zhaolongjie/session-compress -g -y
```

### 方法 2：本地安装
```bash
# 1. 下载 skill
git clone https://github.com/zhaolongjie/session-compress-skill.git

# 2. 复制到 active_skills 目录
cp -r session-compress-skill ~/.copaw/active_skills/session-compress

# 3. 重启 CoPaw
```

### 方法 3：手动创建
```bash
# 1. 创建 skill 目录
mkdir ~/.copaw/active_skills/session-compress

# 2. 复制压缩脚本
cp compress_session.py ~/.copaw/active_skills/session-compress/

# 3. 复制 SKILL.md
cp SKILL.md ~/.copaw/active_skills/session-compress/
```

## 🚀 快速开始

### 第一步：测试脚本
```bash
cd ~/.copaw
python compress_session.py --check
```

### 第二步：配置 Heartbeat
编辑 `HEARTBEAT.md`，添加：
```markdown
## 🔍 Session 压缩检查
- 检查 session 文件大小
- 如果超过阈值，运行：`python compress_session.py`
```

### 第三步：测试压缩
```bash
# 正常模式
python compress_session.py

# 或强制模式（测试用）
python compress_session.py --force
```

### 第四步：验证结果
```bash
# 查看压缩后的 session
python -c "
import json
d = json.load(open('sessions/default_*.json'))
m = d['agent']['memory']
print('Rounds:', len(m['content']))
print('Has summary:', '_compressed_summary' in m)
print('Compressed at:', m.get('_compressed_at'))
"
```

## ⚙️ 配置参数

编辑 `compress_session.py` 开头部分：

```python
# ============ 配置参数 ============
KEEP_LAST = 20                    # 保留最近的对话轮数
TOKEN_THRESHOLD = 100000          # 触发压缩的 token 阈值
BACKUP_ENABLED = True             # 是否创建备份
BACKUP_MAX_COUNT = 10             # 保留的最大备份数量
SESSION_DIR = "~/.copaw/sessions" # Session 目录路径
# ================================
```

### 参数说明

| 参数 | 默认值 | 说明 | 建议值 |
|------|--------|------|--------|
| `KEEP_LAST` | 20 | 保留最近的对话轮数 | 15-30 |
| `TOKEN_THRESHOLD` | 100000 | 触发压缩的 token 阈值 | 90000-110000 |
| `BACKUP_ENABLED` | True | 是否创建备份 | True |
| `BACKUP_MAX_COUNT` | 10 | 保留的最大备份数 | 5-20 |

## 📋 使用场景

### 场景 1：日常自动维护
配置 heartbeat 后自动运行，无需手动干预。

### 场景 2：手动压缩
```bash
# 检查当前状态
python compress_session.py --check

# 执行压缩
python compress_session.py
```

### 场景 3：紧急恢复
```bash
# 如果压缩后有问题，从备份恢复
cd ~/.copaw
cp sessions/backups/default_*.backup_* sessions/default_*.json
```

## 🔧 命令参考

### 基本命令
```bash
# 检查模式（只读，不修改文件）
python compress_session.py --check

# 正常模式（自动压缩超限文件）
python compress_session.py

# 强制压缩（即使未超限）
python compress_session.py --force

# 显示帮助
python compress_session.py --help
```

### 高级选项
```bash
# 指定 session 文件
python compress_session.py --session sessions/default_123.json

# 指定保留轮数
python compress_session.py --keep-last 30

# 指定 token 阈值
python compress_session.py --threshold 80000
```

## 📊 压缩效果

### 典型数据
| 指标 | 压缩前 | 压缩后 | 改善 |
|------|--------|--------|------|
| 文件大小 | ~450 KB | ~50 KB | **节省 88%** |
| 对话轮数 | 142 轮 | 20 轮 | 保留最近 20 轮 |
| Token 估算 | ~30,000 | ~4,200 | **减少 86%** |

### 摘要内容
压缩后生成的摘要包含：
- 📌 关键主题（用户主要问题）
- 💡 重要决策（解决方案、建议）
- 💻 代码片段（关键代码、命令）
- 📅 压缩时间戳
- 📊 压缩统计信息

## 🔒 安全机制

### 备份策略
1. **自动备份**：每次压缩前创建
2. **时间戳命名**：`default_*.backup_YYYYMMDD_HHMMSS`
3. **位置**：`sessions/backups/`
4. **清理**：保留最近 10 个，自动删除旧的

### 恢复流程
如果压缩失败：
1. 检测异常
2. 自动从最新备份恢复
3. 记录错误日志
4. 通知用户

### 数据完整性
- JSON 格式验证
- 必需字段检查
- 压缩前后对比

## 🐛 故障排除

### 问题 1：脚本运行无输出
**原因**：Python 环境问题或编码问题

**解决**：
```bash
# 检查 Python
python --version

# 检查 session 目录
ls -la ~/.copaw/sessions/

# 尝试简单测试
python -c "print('test')"
```

### 问题 2：压缩后丢失上下文
**原因**：`KEEP_LAST` 值太小

**解决**：
```python
# 编辑 compress_session.py
KEEP_LAST = 30  # 增加到 30 或更多
```

### 问题 3：Token 估算不准确
**原因**：估算算法是粗略的

**解决**：
```python
# 调整阈值
TOKEN_THRESHOLD = 90000  # 降低阈值
```

### 问题 4：Heartbeat 不触发
**原因**：Heartbeat 配置问题

**解决**：
1. 检查 `HEARTBEAT.md` 是否存在
2. 检查 AGENTS.md 中的 heartbeat 规则
3. 手动触发 heartbeat 测试

## 📈 监控与维护

### 日常检查
```bash
# 1. 检查 session 大小
ls -lh ~/.copaw/sessions/*.json

# 2. 检查备份数量
ls -la ~/.copaw/sessions/backups/ | wc -l

# 3. 查看压缩日志
cat ~/.copaw/memory/2026-*.md | grep -i compress
```

### 定期维护
- 每周检查备份目录
- 每月审查压缩日志
- 根据需要调整参数

## 🤝 与其他 Skill 集成

### Cron Skill
```bash
# 创建定时压缩任务
copaw cron create \
  --type agent \
  --name "Session 压缩" \
  --cron "0 */2 * * *" \
  --channel console \
  --target-user default \
  --target-session current \
  --text "检查并压缩 session 文件"
```

### Self-Improvement Skill
```bash
# 记录压缩相关的学习
echo "Session 压缩优化经验" >> ~/.learnings/LEARNINGS.md
```

## 📚 技术细节

### Token 估算算法
```python
def estimate_tokens(text):
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    other_chars = len(text) - chinese_chars
    return chinese_chars * 2 + other_chars / 4
```

### 摘要生成逻辑
1. 提取用户消息中的关键问题
2. 识别助手消息中的决策和建议
3. 收集代码片段和命令
4. 生成结构化摘要文本

### 压缩流程
```
读取 session → 估算 token → 判断是否超限 → 
创建备份 → 生成摘要 → 保留近期对话 → 
写入压缩文件 → 验证完整性 → 清理旧备份
```

## 🆘 常见问题

### Q: 压缩会丢失重要信息吗？
A: 不会。压缩保留：
- 最近 20 轮完整对话
- 关键主题和决策摘要
- 所有代码片段
- 完整备份可随时恢复

### Q: 多久压缩一次？
A: 取决于对话量。通常：
- 轻度使用：每周 1-2 次
- 中度使用：每 2-3 天 1 次
- 重度使用：每天 1 次

### Q: 可以自定义摘要格式吗？
A: 可以。编辑 `generate_summary()` 函数，自定义摘要模板。

### Q: 备份文件占用太多空间怎么办？
A: 调整 `BACKUP_MAX_COUNT` 参数，减少保留的备份数量。

## 📄 许可证

MIT License

## 🙏 致谢

感谢所有贡献者和使用者！

---

**维护者**：杰仔  
**版本**：v1.0.0  
**最后更新**：2026-03-09
