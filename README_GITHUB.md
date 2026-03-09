# CoPaw Session 压缩技能

🗜️ 自动压缩 CoPaw session 文件，防止 token 超限错误

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/zhaolongjie/session-compress-skill)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

## 🎯 功能特性

- **智能压缩** - 保留最近 N 轮对话，旧历史压缩为摘要
- **安全备份** - 自动备份，失败恢复
- **自动触发** - Heartbeat 期间自动检查
- **可配置** - 自定义阈值、保留轮数

## 📦 快速安装

```bash
# 方法 1：使用 Skills CLI（推荐）
npx skills add zhaolongjie/session-compress -g -y

# 方法 2：手动安装
git clone https://github.com/zhaolongjie/session-compress-skill.git
cd session-compress-skill
# Windows
install.bat
# Linux/Mac
./install.sh
```

## 🚀 使用

```bash
# 检查模式
python compress_session.py --check

# 正常压缩
python compress_session.py

# 强制压缩
python compress_session.py --force
```

## 📊 压缩效果

| 指标 | 压缩前 | 压缩后 | 改善 |
|------|--------|--------|------|
| 文件大小 | ~450 KB | ~50 KB | 节省 88% |
| 对话轮数 | 142 轮 | 20 轮 | 保留最近 20 轮 |
| Token 估算 | ~30,000 | ~4,200 | 减少 86% |

## 📖 文档

- [快速开始](QUICKSTART.md) - 5 分钟上手
- [安装指南](INSTALL.md) - 详细安装步骤
- [使用说明](README.md) - 完整功能文档
- [技能说明](SKILL.md) - 技术细节

## 🧪 测试

```bash
python tests/test_compress.py
```

## ⚙️ 配置

编辑 `compress_session.py`：

```python
KEEP_LAST = 20                    # 保留轮数
TOKEN_THRESHOLD = 100000          # Token 阈值
BACKUP_ENABLED = True             # 启用备份
BACKUP_MAX_COUNT = 10             # 最大备份数
```

## 🤝 贡献

欢迎提交 issue 和 pull request！

## 📄 许可证

MIT License

## 👤 作者

杰仔 (@zhaolongjie)

---

**🎉 让所有 CoPaw 告别 token 超限烦恼！**
