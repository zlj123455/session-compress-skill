# Heartbeat 配置示例

将此内容添加到你的 `HEARTBEAT.md` 文件中：

```markdown
# HEARTBEAT.md - 定期检查任务

## 📋 每日维护任务
- [ ] 检查 session 文件大小，如果超过阈值则压缩
- [ ] 清理过期的备份文件（保留最近 10 个）
- [ ] 检查 memory 目录，更新长期记忆

## 🔍 Session 压缩检查
当对话历史接近 token 限制时自动压缩 session 文件：

1. **检查 session 文件**：估算 token 使用量
2. **阈值判断**：如果超过 90,000 tokens（131,072 的 70%），触发压缩
3. **压缩策略**：
   - 保留最近 20 轮完整对话
   - 生成摘要：提取关键决策、代码、命令
   - 用"摘要 + 近期对话"替换旧历史
4. **安全备份**：压缩前创建备份文件

## 🛠️ 执行命令
如果检测到需要压缩，运行：
```bash
cd ~/.copaw
python compress_session.py
```

## ⏰ 检查频率
- 每次 heartbeat 时检查（约每 30 分钟）
- 长对话后自动检查

## 📊 监控指标
- 当前 session token 估算
- 压缩历史摘要
- 备份文件数量

---

**注意**：保持此文件简洁以节省 token。定期 review 并更新任务列表。
```

## 使用说明

1. 编辑你的 `HEARTBEAT.md` 文件
2. 复制上面的内容
3. 根据实际情况调整参数（如 token 阈值、保留轮数等）
4. 保存文件

## 验证配置

发送 heartbeat 消息测试：
```
有 HEARTBEAT.md 就读（工作区上下文）。严格遵循。别推测或重复之前聊天的旧任务。
```

CoPaw 应该读取 HEARTBEAT.md 并执行 session 检查任务。
