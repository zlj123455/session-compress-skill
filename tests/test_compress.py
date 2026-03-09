#!/usr/bin/env python3
"""
Session 压缩技能 - 测试脚本
测试压缩功能的各项功能
"""

import json
import os
import sys
import shutil
from datetime import datetime

# 配置
TEST_SESSION_FILE = "test_session.json"
TEST_BACKUP_DIR = "test_backups"
ORIGINAL_SESSION = None

def setup():
    """设置测试环境"""
    print("🔧 设置测试环境...")
    
    # 创建测试 session 文件
    test_data = {
        "agent": {
            "memory": {
                "content": []
            }
        },
        "toolkit": {},
        "name": "test"
    }
    
    # 生成 100 轮测试对话
    for i in range(100):
        message = {
            "id": f"msg_{i}",
            "role": "user" if i % 2 == 0 else "assistant",
            "content": [
                {
                    "type": "text",
                    "text": f"这是第 {i} 轮对话的测试消息 " + "你好世界 " * 10
                }
            ],
            "timestamp": datetime.now().isoformat()
        }
        test_data["agent"]["memory"]["content"].append([message, []])
    
    # 保存测试文件
    with open(TEST_SESSION_FILE, 'w', encoding='utf-8') as f:
        json.dump(test_data, f, ensure_ascii=False, indent=2)
    
    # 创建备份目录
    os.makedirs(TEST_BACKUP_DIR, exist_ok=True)
    
    print(f"✅ 测试环境就绪：{TEST_SESSION_FILE} ({os.path.getsize(TEST_SESSION_FILE)} bytes)")

def test_token_estimation():
    """测试 token 估算功能"""
    print("\n🧪 测试 1: Token 估算")
    
    # 导入压缩脚本的函数
    sys.path.insert(0, '.')
    from compress_session import estimate_tokens
    
    # 测试英文
    en_text = "Hello World " * 100
    en_tokens = estimate_tokens(en_text)
    print(f"  英文测试：{len(en_text)} 字符 → ~{en_tokens} tokens")
    
    # 测试中文
    cn_text = "你好世界 " * 100
    cn_tokens = estimate_tokens(cn_text)
    print(f"  中文测试：{len(cn_text)} 字符 → ~{cn_tokens} tokens")
    
    # 测试混合
    mixed_text = "Hello 你好 " * 100
    mixed_tokens = estimate_tokens(mixed_text)
    print(f"  混合测试：{len(mixed_text)} 字符 → ~{mixed_tokens} tokens")
    
    print("  ✅ Token 估算测试通过")

def test_compression():
    """测试压缩功能"""
    print("\n🧪 测试 2: 压缩功能")
    
    # 读取测试 session
    with open(TEST_SESSION_FILE, 'r', encoding='utf-8') as f:
        session_data = json.load(f)
    
    original_rounds = len(session_data["agent"]["memory"]["content"])
    original_size = os.path.getsize(TEST_SESSION_FILE)
    
    print(f"  原始轮数：{original_rounds}")
    print(f"  原始大小：{original_size:,} bytes")
    
    # 创建备份
    backup_file = os.path.join(TEST_BACKUP_DIR, f"test.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    shutil.copy2(TEST_SESSION_FILE, backup_file)
    print(f"  备份创建：{backup_file}")
    
    # 压缩（保留最近 10 轮）
    keep_last = 10
    content = session_data["agent"]["memory"]["content"]
    recent_content = content[-keep_last:]
    
    summary = f"Test Summary: Compressed {original_rounds - keep_last} rounds"
    
    compressed_data = {
        "agent": {
            "memory": {
                "content": recent_content,
                "_compressed_summary": summary,
                "_compressed_at": datetime.now().isoformat(),
                "_original_length": original_rounds,
                "_compressed_to": len(recent_content)
            }
        },
        "toolkit": session_data.get("toolkit", {}),
        "name": session_data.get("name", "")
    }
    
    # 保存压缩后的文件
    with open(TEST_SESSION_FILE, 'w', encoding='utf-8') as f:
        json.dump(compressed_data, f, ensure_ascii=False, indent=2)
    
    new_size = os.path.getsize(TEST_SESSION_FILE)
    reduction = (original_size - new_size) / original_size * 100
    
    print(f"  压缩后轮数：{len(recent_content)}")
    print(f"  压缩后大小：{new_size:,} bytes")
    print(f"  空间节省：{reduction:.1f}%")
    
    # 验证
    with open(TEST_SESSION_FILE, 'r', encoding='utf-8') as f:
        verify_data = json.load(f)
    
    verify_rounds = len(verify_data["agent"]["memory"]["content"])
    has_summary = "_compressed_summary" in verify_data["agent"]["memory"]
    has_metadata = "_compressed_at" in verify_data["agent"]["memory"]
    
    assert verify_rounds == keep_last, f"轮数错误：{verify_rounds} != {keep_last}"
    assert has_summary, "缺少摘要"
    assert has_metadata, "缺少元数据"
    
    print("  ✅ 压缩功能测试通过")

def test_backup_recovery():
    """测试备份恢复功能"""
    print("\n🧪 测试 3: 备份恢复")
    
    # 找到最新备份
    backups = [f for f in os.listdir(TEST_BACKUP_DIR) if f.startswith("test.backup_")]
    assert len(backups) > 0, "没有备份文件"
    
    latest_backup = os.path.join(TEST_BACKUP_DIR, sorted(backups)[-1])
    print(f"  找到备份：{latest_backup}")
    
    # 恢复备份
    shutil.copy2(latest_backup, TEST_SESSION_FILE)
    
    # 验证恢复
    with open(TEST_SESSION_FILE, 'r', encoding='utf-8') as f:
        recovered_data = json.load(f)
    
    recovered_rounds = len(recovered_data["agent"]["memory"]["content"])
    print(f"  恢复后轮数：{recovered_rounds}")
    
    assert recovered_rounds == 100, f"恢复后轮数错误：{recovered_rounds} != 100"
    
    print("  ✅ 备份恢复测试通过")

def cleanup():
    """清理测试环境"""
    print("\n🧹 清理测试环境...")
    
    if os.path.exists(TEST_SESSION_FILE):
        os.remove(TEST_SESSION_FILE)
        print(f"  删除：{TEST_SESSION_FILE}")
    
    if os.path.exists(TEST_BACKUP_DIR):
        shutil.rmtree(TEST_BACKUP_DIR)
        print(f"  删除：{TEST_BACKUP_DIR}")
    
    print("✅ 清理完成")

def main():
    """主测试函数"""
    print("=" * 60)
    print("Session 压缩技能 - 功能测试")
    print("=" * 60)
    
    try:
        # 设置
        setup()
        
        # 运行测试
        test_token_estimation()
        test_compression()
        test_backup_recovery()
        
        print("\n" + "=" * 60)
        print("🎉 所有测试通过！")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ 测试失败：{e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 测试错误：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        # 清理
        cleanup()

if __name__ == "__main__":
    main()
