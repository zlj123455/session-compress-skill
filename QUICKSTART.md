# 🚀 快速开始 - Session 压缩技能

## 5 分钟快速上手

### 步骤 1：安装技能

#### 方法 A：使用 Skills CLI（推荐）
```bash
npx skills add zhaolongjie/session-compress -g -y
```

#### 方法 B：手动安装
```bash
# Windows
cd C:\Users\zhaolongjie\.copaw\session-compress-skill
install.bat

# Linux/Mac
cd ~/.copaw/session-compress-skill
chmod +x install.sh
./install.sh
```

### 步骤 2：测试安装
```bash
cd ~/.copaw
python active_skills/session-compress/compress_session.py --check
```

看到以下输出表示安装成功：
```
============================================================
CoPaw Session 压缩工具
Session 目录：C:\Users\zhaolongjie\.copaw\sessions
Token 阈值：100,000
保留最近轮数：20
============================================================
```

### 步骤 3：配置 Heartbeat（可选，用于自动触发）

编辑 `~/.copaw/HEARTBEAT.md`，添加：
```markdown
## 🔍 Session 压缩检查
- 检查 session 文件大小
- 如果超过阈值，运行：`python compress_session.py`
```

### 步骤 4：测试压缩

#### 检查模式（安全，不修改文件）
```bash
python compress_session.py --check
```

#### 正常模式（自动压缩超限文件）
```bash
python compress_session.py
```

#### 强制压缩（测试用）
```bash
python compress_session.py --force
```

## ✅ 验证结果

### 检查压缩效果
```bash
python -c "
import json
d = json.load(open('sessions/default_*.json'))
m = d['agent']['memory']
print('对话轮数:', len(m['content']))
print('有摘要:', '_compressed_summary' in m)
print('压缩时间:', m.get('_compressed_at', 'N/A'))
"
```

### 检查备份
```bash
# Windows
dir sessions\backups\

# Linux/Mac
ls -la sessions/backups/
```

## 🎯 常用命令

```bash
# 查看帮助
python compress_session.py --help

# 检查当前状态
python compress_session.py --check

# 执行压缩
python compress_session.py

# 强制压缩
python compress_session.py --force

# 自定义保留轮数
python compress_session.py --keep-last 30

# 自定义阈值
python compress_session.py --threshold 80000
```

## 🔧 配置参数

编辑 `compress_session.py` 开头部分：

```python
KEEP_LAST = 20                    # 保留最近的对话轮数
TOKEN_THRESHOLD = 100000          # 触发压缩的 token 阈值
BACKUP_ENABLED = True             # 是否创建备份
BACKUP_MAX_COUNT = 10             # 保留的最大备份数量
```

## 🆘 遇到问题？

### 问题 1：找不到 Python
```bash
# 检查 Python 安装
python --version

# 如果未安装，下载：https://www.python.org/downloads/
```

### 问题 2：脚本无输出
```bash
# 尝试直接运行 Python
python compress_session.py --help
```

### 问题 3：权限错误
```bash
# Windows：以管理员身份运行
# Linux/Mac：添加执行权限
chmod +x compress_session.py
```

### 问题 4：需要恢复数据
```bash
# 从备份恢复
cp sessions/backups/default_*.backup_* sessions/default_*.json
```

## 📚 更多资源

- **详细文档**：README.md
- **技能说明**：SKILL.md
- **配置示例**：examples/
- **测试脚本**：tests/test_compress.py

## 🎉 完成！

现在你的 CoPaw 已经学会 session 压缩技能了！

- ✅ 自动监控 token 使用
- ✅ 智能压缩历史对话
- ✅ 安全备份数据
- ✅ 防止 token 超限错误

**下次 heartbeat 时会自动检查并压缩！**

---

**需要帮助？** 查看 README.md 或提交 issue。
