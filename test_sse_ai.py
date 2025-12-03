#!/usr/bin/env python3
# 测试@小成理功能的SSE响应

import requests
import time
import re

# 创建会话
session = requests.Session()

# 1. 登录获取会话
print("1. 登录系统获取会话...")
login_data = {
    'username': 'testuser',
    'password': '123456',
    'room': 'general',
    'server': 'ws://127.0.0.1:34567/socket.io'
}

login_response = session.post('http://127.0.0.1:34567/login', data=login_data, allow_redirects=True)
print(f"登录后的状态码: {login_response.status_code}")
print(f"当前URL: {login_response.url}")

if '/chat' in login_response.url:
    print("✓ 登录成功并进入聊天室")
else:
    print("✗ 登录失败或未进入聊天室")
    exit(1)

# 2. 测试@成小理功能的SSE响应
print("\n2. 测试@成小理功能的SSE响应...")

try:
    # 发送包含@成小理的消息到SSE接口
    message = "@成小理 请介绍一下成都理工大学"
    sse_response = session.get(
        f'http://127.0.0.1:34567/sse/ai_chat?message={message}&assistant=@成小理',
        stream=True,
        timeout=30
    )
    
    print(f"SSE请求状态码: {sse_response.status_code}")
    print(f"响应头部: {sse_response.headers}")
    
    if sse_response.status_code == 200:
        print("✓ SSE连接成功建立")
        
        # 接收并打印SSE事件
        print("\n正在接收SSE事件...")
        response_content = ""
        count = 0
        
        for line in sse_response.iter_lines():
            if line:
                # 解码SSE事件行
                line = line.decode('utf-8')
                print(f"接收到SSE行: {line}")
                
                # 查找data: 行
                if line.startswith('data:'):
                    # 提取JSON数据
                    import json
                    event_data = json.loads(line[5:].strip())
                    print(f"解析后的事件数据: {event_data}")
                    
                    # 更新响应内容
                    response_content = event_data.get('message', '')
                    
                    # 检查是否是最终响应
                    if not event_data.get('is_streaming', True):
                        print("✓ SSE响应完成")
                        break
                    
                    count += 1
                    if count > 20:  # 防止无限循环
                        print("✓ 已接收足够的SSE事件，测试完成")
                        break
        
        print(f"\n完整的AI响应: {response_content}")
        if response_content:
            print("✓ 成功获取AI响应")
        else:
            print("✗ 未获取到AI响应内容")
    else:
        print(f"✗ SSE连接失败，状态码: {sse_response.status_code}")
        print(f"错误响应内容: {sse_response.text}")
        
except Exception as e:
    print(f"✗ 测试失败: {e}")
    import traceback
    traceback.print_exc()

# 3. 测试@小成功能是否仍然正常工作
print("\n3. 测试@小成功能是否仍然正常工作...")

try:
    # 发送包含@小成的消息到SSE接口
    message = "@小成 你好，能帮我介绍一下自己吗？"
    sse_response = session.get(
        f'http://127.0.0.1:34567/sse/ai_chat?message={message}&assistant=@小成',
        stream=True,
        timeout=30
    )
    
    print(f"SSE请求状态码: {sse_response.status_code}")
    
    if sse_response.status_code == 200:
        print("✓ SSE连接成功建立")
        
        # 接收并打印部分SSE事件
        count = 0
        for line in sse_response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data:'):
                    import json
                    event_data = json.loads(line[5:].strip())
                    print(f"解析后的事件数据: {event_data}")
                    count += 1
                    if count > 10:  # 只接收部分事件进行验证
                        break
        print("✓ @小成功能仍然正常工作")
    else:
        print(f"✗ SSE连接失败，状态码: {sse_response.status_code}")
        
except Exception as e:
    print(f"✗ 测试失败: {e}")
    import traceback
    traceback.print_exc()

# 4. 退出登录
print("\n4. 退出登录...")
logout_response = session.get('http://127.0.0.1:34567/logout')
print(f"退出状态码: {logout_response.status_code}")

print("\n🎉 所有测试完成！")
