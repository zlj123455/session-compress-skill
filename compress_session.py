#!/usr/bin/env python3
"""
Session 压缩脚本 - 自动摘要并压缩 CoPaw session 文件
防止 token 超出限制 (131072 tokens)

功能：
1. 监控 session 文件大小，估算 token 使用量
2. 智能摘要：保留重要决策、代码、命令
3. 压缩历史：用摘要替换旧对话，保留近期上下文
4. 安全备份：修改前创建备份

使用方式：
1. 手动运行：python compress_session.py
2. 定时任务：cron 每30分钟检查一次
3. Heartbeat：在 HEARTBEAT.md 中添加检查任务

配置参数：
- KEEP_LAST: 保留最近的对话轮数
- TOKEN_THRESHOLD: 触发压缩的token阈值 (默认 100000)
- BACKUP_ENABLED: 是否创建备份
"""

import json
import os
import sys
import shutil
from datetime import datetime
from typing import Dict, List, Any, Tuple
import re

# 配置参数
KEEP_LAST = 20  # 保留最近的对话轮数
TOKEN_THRESHOLD = 100000  # 触发压缩的token阈值 (约100K)
BACKUP_ENABLED = True
SESSION_DIR = os.path.join(os.path.expanduser("~"), ".copaw", "sessions")
BACKUP_DIR = os.path.join(SESSION_DIR, "backups")

# 简单的token估算 (英文: 1 token ≈ 4字符，中文: 1 token ≈ 2字符)
def estimate_tokens(text: str) -> int:
    """
    估算文本的token数量
    简单估算：英文1 token ≈ 4字符，中文1 token ≈ 2字符
    """
    if not text:
        return 0
    
    # 粗略估算：中文字符数 * 2 + 英文字符数 / 4
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    total_chars = len(text)
    other_chars = total_chars - chinese_chars
    
    # 估算token数
    tokens = chinese_chars * 2 + other_chars / 4
    return int(tokens)

def estimate_session_tokens(session_data: Dict) -> int:
    """
    估算整个session的token使用量
    """
    if not session_data or "agent" not in session_data:
        return 0
    
    content = session_data.get("agent", {}).get("memory", {}).get("content", [])
    total_tokens = 0
    
    for message_pair in content:
        if not isinstance(message_pair, list) or len(message_pair) < 1:
            continue
        
        message = message_pair[0]
        if not isinstance(message, dict):
            continue
        
        # 提取消息内容
        message_content = message.get("content", [])
        for content_item in message_content:
            if isinstance(content_item, dict):
                if content_item.get("type") == "text":
                    text = content_item.get("text", "")
                    total_tokens += estimate_tokens(text)
                elif content_item.get("type") == "thinking":
                    thinking = content_item.get("thinking", "")
                    total_tokens += estimate_tokens(thinking)
                elif content_item.get("type") == "tool_use":
                    # 工具调用也占用token
                    tool_input = json.dumps(content_item.get("input", {}))
                    total_tokens += estimate_tokens(tool_input)
                elif content_item.get("type") == "tool_result":
                    tool_output = json.dumps(content_item.get("output", []))
                    total_tokens += estimate_tokens(tool_output)
    
    return total_tokens

def extract_key_messages(session_data: Dict) -> List[Dict]:
    """
    提取关键消息：用户消息和助手的主要响应
    过滤掉详细的工具调用结果和思考过程
    """
    content = session_data.get("agent", {}).get("memory", {}).get("content", [])
    key_messages = []
    
    for i, message_pair in enumerate(content):
        if not isinstance(message_pair, list) or len(message_pair) < 1:
            continue
        
        message = message_pair[0]
        if not isinstance(message, dict):
            continue
        
        role = message.get("role", "")
        name = message.get("name", "")
        
        # 提取消息文本
        message_texts = []
        thinking_text = ""
        
        for content_item in message.get("content", []):
            if isinstance(content_item, dict):
                if content_item.get("type") == "text":
                    text = content_item.get("text", "")
                    if text:
                        message_texts.append(text)
                elif content_item.get("type") == "thinking":
                    thinking_text = content_item.get("thinking", "")
        
        full_text = " ".join(message_texts)
        
        # 判断是否是关键消息
        is_important = False
        keywords = ["错误", "问题", "解决", "代码", "命令", "部署", "配置", 
                   "error", "issue", "fix", "code", "command", "deploy", "config"]
        
        # 用户消息总是重要
        if role == "user" and full_text:
            is_important = True
        # 助手消息包含关键信息
        elif role == "assistant" and any(keyword in full_text.lower() for keyword in keywords):
            is_important = True
        # 包含代码片段
        elif "```" in full_text:
            is_important = True
        
        if is_important or role == "user":
            key_messages.append({
                "index": i,
                "role": role,
                "name": name,
                "text": full_text[:500],  # 截断
                "thinking": thinking_text[:300] if thinking_text else "",
                "timestamp": message.get("timestamp", "")
            })
    
    return key_messages

def generate_summary(key_messages: List[Dict]) -> str:
    """
    生成对话摘要
    """
    if not key_messages:
        return "无重要对话内容"
    
    summary_parts = []
    
    # 按角色分组
    user_msgs = [msg for msg in key_messages if msg["role"] == "user"]
    assistant_msgs = [msg for msg in key_messages if msg["role"] == "assistant"]
    
    # 提取主题
    topics = []
    for msg in user_msgs[:5]:  # 只看前5条用户消息
        text = msg["text"].strip()
        if len(text) > 20:
            topics.append(text[:100])
    
    summary_parts.append(f"### 对话摘要 ({datetime.now().strftime('%Y-%m-%d %H:%M')})")
    summary_parts.append(f"总对话轮数: {len(user_msgs) + len(assistant_msgs)}")
    
    if topics:
        summary_parts.append("\n**主要讨论主题**:")
        for i, topic in enumerate(topics[:3], 1):
            summary_parts.append(f"{i}. {topic}")
    
    # 重要发现或决策
    important_decisions = []
    for msg in assistant_msgs:
        text = msg["text"].lower()
        if any(keyword in text for keyword in ["结论", "决定", "建议", "方案", "解决"]):
            important_decisions.append(msg["text"][:200])
    
    if important_decisions:
        summary_parts.append("\n**重要决策/结论**:")
        for i, decision in enumerate(important_decisions[:3], 1):
            summary_parts.append(f"{i}. {decision}")
    
    # 代码/命令相关
    code_commands = []
    for msg in assistant_msgs:
        if "```" in msg["text"]:
            # 提取代码语言
            code_match = re.search(r'```(\w+)?\n(.*?)\n```', msg["text"], re.DOTALL)
            if code_match:
                lang = code_match.group(1) or "code"
                code = code_match.group(2)[:100]
                code_commands.append(f"{lang}: {code}")
    
    if code_commands:
        summary_parts.append("\n**相关代码/命令**:")
        for i, code in enumerate(code_commands[:3], 1):
            summary_parts.append(f"{i}. {code}")
    
    return "\n".join(summary_parts)

def compress_session(session_data: Dict, keep_last: int = KEEP_LAST) -> Tuple[Dict, str]:
    """
    压缩session数据
    返回压缩后的数据和摘要文本
    """
    content = session_data.get("agent", {}).get("memory", {}).get("content", [])
    
    if len(content) <= keep_last:
        # 不需要压缩
        return session_data, "对话轮数较少，无需压缩"
    
    # 提取关键消息生成摘要
    key_messages = extract_key_messages(session_data)
    summary = generate_summary(key_messages)
    
    # 保留最近的对话
    recent_content = content[-keep_last:] if keep_last > 0 else []
    
    # 创建压缩后的session数据
    compressed_data = {
        "agent": {
            "memory": {
                "content": recent_content,
                "_compressed_summary": summary,
                "_compressed_at": datetime.now().isoformat(),
                "_original_length": len(content),
                "_compressed_to": len(recent_content)
            }
        },
        "toolkit": session_data.get("toolkit", {}),
        "name": session_data.get("name", ""),
        "_sys_prompt": session_data.get("_sys_prompt", "")
    }
    
    return compressed_data, summary

def backup_session_file(filepath: str) -> str:
    """
    创建session文件备份
    返回备份文件路径
    """
    if not BACKUP_ENABLED or not os.path.exists(filepath):
        return ""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.basename(filepath)
    backup_filename = f"{filename}.backup_{timestamp}"
    backup_path = os.path.join(BACKUP_DIR, backup_filename)
    
    # 确保备份目录存在
    os.makedirs(BACKUP_DIR, exist_ok=True)
    
    # 复制文件
    shutil.copy2(filepath, backup_path)
    print(f"✅ 已创建备份: {backup_path}")
    return backup_path

def cleanup_old_backups(max_backups: int = 10):
    """
    清理旧的备份文件，只保留最近的一些
    """
    if not os.path.exists(BACKUP_DIR):
        return
    
    backups = []
    for filename in os.listdir(BACKUP_DIR):
        if filename.endswith(".backup_"):
            filepath = os.path.join(BACKUP_DIR, filename)
            mtime = os.path.getmtime(filepath)
            backups.append((mtime, filepath))
    
    # 按修改时间排序，最新的在前
    backups.sort(reverse=True)
    
    # 删除多余的备份
    for i in range(max_backups, len(backups)):
        _, filepath = backups[i]
        try:
            os.remove(filepath)
            print(f"🗑️  删除旧备份: {os.path.basename(filepath)}")
        except Exception as e:
            print(f"⚠️  删除备份失败 {filepath}: {e}")

def process_session_file(session_file: str, force: bool = False, check: bool = False) -> bool:
    """
    处理单个session文件
    force: 是否强制压缩（即使token未超限）
    check: 只检查，不实际修改文件
    返回是否进行了压缩（或需要压缩）
    """
    print(f"\n📂 处理session文件: {session_file}")
    
    # 读取session文件
    try:
        with open(session_file, 'r', encoding='utf-8') as f:
            session_data = json.load(f)
    except Exception as e:
        print(f"❌ 读取session文件失败: {e}")
        return False
    
    # 估算token
    token_count = estimate_session_tokens(session_data)
    print(f"📊 Token估算: {token_count:,} / {TOKEN_THRESHOLD:,}")
    
    # 检查是否需要压缩
    needs_compression = force or token_count >= TOKEN_THRESHOLD
    
    if not needs_compression:
        print("✅ Token未超限，无需压缩")
        return False
    
    print(f"⚠️  Token超过阈值{' (强制模式)' if force else ''}")
    
    if check:
        print("🔍 检查模式：只显示信息，不修改文件")
        # 显示摘要预览
        compressed_data, summary = compress_session(session_data, KEEP_LAST)
        print(f"  原始轮数: {compressed_data['agent']['memory']['_original_length']}")
        print(f"  压缩后轮数: {compressed_data['agent']['memory']['_compressed_to']}")
        print(f"  摘要预览: {summary[:200]}...")
        return True  # 表示需要压缩
    
    print("开始压缩...")
    
    # 创建备份
    backup_file = backup_session_file(session_file)
    
    # 压缩session
    compressed_data, summary = compress_session(session_data, KEEP_LAST)
    
    # 保存压缩后的文件
    try:
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(compressed_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Session压缩完成!")
        print(f"  原始轮数: {compressed_data['agent']['memory']['_original_length']}")
        print(f"  压缩后轮数: {compressed_data['agent']['memory']['_compressed_to']}")
        print(f"  摘要: {summary[:100]}...")
        
        if backup_file:
            print(f"  备份位置: {backup_file}")
        
        return True
    except Exception as e:
        print(f"❌ 保存压缩文件失败: {e}")
        
        # 如果备份存在，尝试恢复
        if backup_file and os.path.exists(backup_file):
            try:
                shutil.copy2(backup_file, session_file)
                print(f"🔄 已从备份恢复: {backup_file}")
            except Exception as restore_error:
                print(f"❌ 恢复备份失败: {restore_error}")
        
        return False

def find_session_files() -> List[str]:
    """
    查找所有session文件
    """
    if not os.path.exists(SESSION_DIR):
        print(f"❌ Session目录不存在: {SESSION_DIR}")
        return []
    
    session_files = []
    for filename in os.listdir(SESSION_DIR):
        if filename.endswith('.json') and not filename.startswith('.'):
            filepath = os.path.join(SESSION_DIR, filename)
            session_files.append(filepath)
    
    return session_files

def main():
    """主函数"""
    print("=" * 60)
    print("CoPaw Session 压缩工具")
    print(f"Session目录: {SESSION_DIR}")
    print(f"Token阈值: {TOKEN_THRESHOLD:,}")
    print(f"保留最近轮数: {KEEP_LAST}")
    print("=" * 60)
    
    # 参数解析
    force = "--force" in sys.argv
    check = "--check" in sys.argv or "--dry-run" in sys.argv
    
    if check:
        print("🔍 检查模式：只显示信息，不修改文件")
    if force and not check:
        print("⚠️  强制压缩模式")
    
    # 显示帮助
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\n📖 使用说明:")
        print("  python compress_session.py          # 正常模式（自动压缩超限文件）")
        print("  python compress_session.py --check  # 检查模式（不修改文件）")
        print("  python compress_session.py --force  # 强制压缩（即使未超限）")
        print("  python compress_session.py --help   # 显示帮助")
        return
    
    # 查找session文件
    session_files = find_session_files()
    if not session_files:
        print("❌ 未找到session文件")
        return
    
    print(f"找到 {len(session_files)} 个session文件")
    
    # 处理每个文件
    compressed_count = 0
    needs_compression_count = 0
    
    for session_file in session_files:
        result = process_session_file(session_file, force, check)
        if result:
            if check:
                needs_compression_count += 1
            else:
                compressed_count += 1
    
    # 清理旧备份（如果不是检查模式）
    if not check:
        cleanup_old_backups()
    
    print(f"\n{'='*60}")
    
    if check:
        print(f"检查完成! {needs_compression_count}/{len(session_files)} 个文件需要压缩")
        if needs_compression_count > 0:
            print("\n💡 建议运行以下命令进行压缩:")
            print(f"  python compress_session.py{' --force' if force else ''}")
    else:
        print(f"处理完成! 压缩了 {compressed_count}/{len(session_files)} 个文件")
        if compressed_count > 0:
            print("\n💡 建议:")
            print("1. 设置定时任务: 每30分钟运行一次此脚本")
            print("2. 在 HEARTBEAT.md 中添加session检查")
            print("3. 监控 token 使用情况，调整阈值")

if __name__ == "__main__":
    main()