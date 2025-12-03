#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试@成小理AI对话功能的改进
模拟聊天室的消息处理流程
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import process_ai_chat
import socketio
import threading
import time

# 模拟socketio.emit函数
def mock_emit(event, data, room=None):
    print(f"[emit] {event} - Room: {room}")
    if event == 'message':
        if data['type'] == 'system':
            print(f"  {data['message']}")
        elif data['type'] == 'text':
            print(f"  {data['username']}: {data['message']} ({data['timestamp']})")
        elif data['type'] == 'ai':
            print(f"  {data['username']}: {data['message']} ({data['timestamp']}) [Streaming: {data['is_streaming']}]")
        elif data['type'] == 'ai_update':
            print(f"  Update: {data['message']} [Streaming: {data['is_streaming']}]")
        else:
            print(f"  {data}")

# 替换main.py中的socketio.emit为mock_emit
import main
main.socketio.emit = mock_emit

# 测试用例
AI_ASSISTANT_NAME_LI = "@成小理"

def test_ai_chat():
    print("测试@成小理AI对话功能改进")
    print("=" * 50)
    
    # 模拟用户在聊天室中发送的消息
    test_messages = [
        "@成小理 你好",
        "@成小理 今天天气怎么样？",
        "@成小理 什么是人工智能？",
        "@成小理 推荐一本好书",
        "@成小理 如何学习Python编程？",
        "@成小理 成都理工大学的历史",
    ]
    
    for message in test_messages:
        print(f"\n发送消息: {message}")
        print("处理中...")
        
        # 在后台线程中处理AI对话
        thread = threading.Thread(
            target=process_ai_chat,
            args=(message, "test_user", "general", AI_ASSISTANT_NAME_LI)
        )
        thread.start()
        thread.join(timeout=10)  # 设置超时，避免线程卡死
        
        print("-" * 50)

if __name__ == "__main__":
    test_ai_chat()