# Session 压缩技能 - 安装指南

## 📦 安装方法

### 方法 1：使用 Skills CLI（推荐）

```bash
npx skills add zhaolongjie/session-compress -g -y
```

**优点**：
- ✅ 一键安装
- ✅ 自动配置
- ✅ 易于更新

### 方法 2：手动安装（Windows）

```bash
# 1. 进入 skill 目录
cd C:\Users\zhaolongjie\.copaw\session-compress-skill

# 2. 运行安装脚本
install.bat

# 3. 验证安装
python active_skills/session-compress/compress_session.py --check
```

### 方法 3：手动安装（Linux/Mac）

```bash
# 1. 进入 skill 目录
cd ~/.copaw/session-compress-skill

# 2. 运行安装脚本
chmod +x install.sh
./install.sh

# 3. 验证安装
python active_skills/session-compress/compress_session.py --check
```

### 方法 4：完全手动

```bash
# 1. 复制文件到 active_skills 目录
cp -r session-compress-skill ~/.copaw/active_skills/session-compress

# 2. 验证文件存在
ls -la ~/.copaw/active_skills/session-compress/

# 应该看到：
# - compress_session.py
# - SKILL.md
# - README.md
# - examples/
# - tests/
```

## ✅ 验证安装

### 测试 1：检查脚本
```bash
cd ~/.copaw
python active_skills/session-compress/compress_session.py --check
```

**预期输出**：
```
============================================================
CoPaw Session 压缩工具
Session 目录：~/.copaw/sessions
Token 阈值：100,000
保留最近轮数：20
============================================================
找到 1 个 session 文件
```

### 测试 2：运行测试
```bash
cd ~/.copaw/active_skills/session-compress
python tests/test_compress.py
```

**预期输出**：
```
============================================================
Session 压缩技能 - 功能测试
============================================================
🔧 设置测试环境...
🧪 测试 1: Token 估算
  ✅ Token 估算测试通过
🧪 测试 2: 压缩功能
  ✅ 压缩功能测试通过
🧪 测试 3: 备份恢复
  ✅ 备份恢复测试通过
============================================================
🎉 所有测试通过！
============================================================
```

## 🔧 配置

### 基础配置
编辑 `~/.copaw/active_skills/session-compress/compress_session.py`：

```python
# 修改这些参数
KEEP_LAST = 20                    # 保留最近的对话轮数
TOKEN_THRESHOLD = 100000          # 触发压缩的 token 阈值
BACKUP_ENABLED = True             # 是否创建备份
BACKUP_MAX_COUNT = 10             # 保留的最大备份数量
```

### 配置 Heartbeat（自动触发）

编辑 `~/.copaw/HEARTBEAT.md`，添加：

```markdown
## 🔍 Session 压缩检查
- 检查 session 文件大小
- 如果超过阈值，运行：`python compress_session.py`
```

### 配置 AGENTS.md（集成规则）

编辑 `~/.copaw/AGENTS.md`，在 heartbeat 部分添加：

```markdown
### 🗜️ Session 压缩（Heartbeat 期间）
当对话历史接近 token 限制时，利用 heartbeat 自动压缩 session 文件...
```

详细配置参考 `examples/agents_config.md`

## 🚀 使用

### 手动压缩
```bash
# 检查模式
python compress_session.py --check

# 正常模式
python compress_session.py

# 强制模式
python compress_session.py --force
```

### 自动触发
配置 heartbeat 后，每次 heartbeat 时自动检查并压缩。

## 🆘 故障排除

### 问题：找不到 Python
```bash
# 检查 Python 安装
python --version

# 如果未安装，访问 https://www.python.org/downloads/
```

### 问题：权限错误
```bash
# Linux/Mac
chmod +x compress_session.py

# Windows：以管理员身份运行
```

### 问题：脚本无输出
```bash
# 检查 session 目录
ls -la ~/.copaw/sessions/

# 检查 Python 路径
which python
```

### 问题：压缩后数据丢失
```bash
# 从备份恢复
cp ~/.copaw/sessions/backups/default_*.backup_* ~/.copaw/sessions/default_*.json
```

## 📚 文档

- **QUICKSTART.md** - 5 分钟快速上手
- **README.md** - 详细使用说明
- **SKILL.md** - 技能技术文档
- **examples/** - 配置示例
- **tests/** - 测试脚本

## 🔄 更新

```bash
# 使用 Skills CLI 更新
npx skills update zhaolongjie/session-compress

# 或手动更新
cd ~/.copaw/active_skills/session-compress
git pull  # 如果使用 git
```

## 🗑️ 卸载

```bash
# Windows
cd C:\Users\zhaolongjie\.copaw\session-compress-skill
uninstall.bat

# Linux/Mac
cd ~/.copaw/session-compress-skill
./uninstall.sh

# 或手动删除
rm -rf ~/.copaw/active_skills/session-compress
```

## 📞 支持

- **问题反馈**：提交 issue
- **功能建议**：提交 feature request
- **文档问题**：提交 PR

---

**安装完成后，查看 QUICKSTART.md 开始使用！**
