# AGENTS.md 配置示例

将以下内容添加到你的 `AGENTS.md` 文件的 heartbeat 部分：

```markdown
### 🗜️ Session 压缩（Heartbeat 期间）
当对话历史接近 token 限制时，利用 heartbeat 自动压缩 session 文件，防止出现 `BadRequestError: maximum context length` 错误：

**触发条件**（任一满足即执行压缩）：
1. Session 文件大小 > 500KB
2. 估算 token 使用量 > 90,000（131,072 的 70%）
3. 距离上次压缩 > 24 小时且对话轮数 > 50

**压缩步骤**：
1. **创建备份**：在 `sessions/backups/` 目录下创建时间戳备份
2. **读取 session**：解析 JSON，提取对话历史
3. **生成摘要**：
   - 保留用户所有消息
   - 保留助手的关键消息（包含代码/命令/错误/决策）
   - 提取主题、重要决策、代码片段
4. **压缩历史**：
   - 保留最近 20 轮完整对话
   - 旧历史替换为摘要
   - 添加 `_compressed_summary` 字段记录压缩信息
5. **保存文件**：写入压缩后的 session，保留原格式
6. **清理备份**：保留最近 10 个备份，删除旧的

**执行命令**（heartbeat 时自动运行）：
```bash
cd ~/.copaw
python compress_session.py
```

**检查频率**：
- 每次 heartbeat 时检查（约每 30 分钟）
- 长对话后自动检查
- 手动触发：用户提及"压缩 session"或"token 超限"

**安全措施**：
- 压缩前必备份
- 失败时自动恢复备份
- 记录压缩日志到 `memory/YYYY-MM-DD.md`
```

## 使用说明

1. 找到你的 `AGENTS.md` 文件
2. 定位到 `## 💓 Heartbeats - 要主动！` 部分
3. 在适当位置添加上面的配置
4. 保存文件

## 位置建议

最佳插入位置：
- 在 "### 🔄 记忆维护（Heartbeat 期间）" 之后
- 或在 "## 📍 代码协作规范" 之前

## 验证配置

1. 重启 CoPaw（如果需要）
2. 发送 heartbeat 消息
3. 检查是否执行 session 压缩任务
