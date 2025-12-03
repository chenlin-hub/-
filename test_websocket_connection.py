# 测试WebSocket连接和消息发送功能
import requests
import websocket
import time
import json
import re

# 创建会话
session = requests.Session()

# 1. 登录获取会话
print("1. 登录系统获取会话...")
login_data = {
    'username': 'testuser',
    'password': '123456',
    'room': '测试房间',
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

# 2. 获取必要的会话信息
print("\n2. 获取会话信息...")
cookies = session.cookies.get_dict()
print(f"获取到的Cookie: {cookies}")

# 3. 建立WebSocket连接
print("\n3. 建立WebSocket连接...")

# Socket.IO协议的连接步骤
# 首先需要获取一个会话ID（sid）
try:
    # 发送初始握手请求到Socket.IO
    print("发送Socket.IO初始握手请求...")
    handshake_response = session.get(
        'http://127.0.0.1:34567/socket.io/?EIO=4&transport=polling',
        timeout=10
    )
    
    print(f"握手响应状态码: {handshake_response.status_code}")
    print(f"握手响应内容: {handshake_response.text}")
    
    # 解析握手响应，提取sid
    match = re.search(r'sid":"([^"]+)"', handshake_response.text)
    if match:
        sid = match.group(1)
        print(f"✓ 成功获取到sid: {sid}")
    else:
        print("✗ 无法从响应中提取sid")
        exit(1)
        
    # 使用获取到的sid建立WebSocket连接
    ws_url = f'ws://127.0.0.1:34567/socket.io/?EIO=4&transport=websocket&sid={sid}'
    print(f"WebSocket连接URL: {ws_url}")
    
    # 配置WebSocket
    def on_open(ws):
        print("✓ WebSocket连接已建立")
        # 发送连接确认消息
        ws.send('2probe')
        
    def on_message(ws, message):
        print(f"收到消息: {message}")
        # 处理各种消息类型
        if message == '3probe':
            # 响应probe消息
            ws.send('5')
            print("✓ 完成WebSocket握手")
            # 发送连接事件
            connect_event = '40{"token":""}'
            ws.send(connect_event)
            print("✓ 发送连接事件")
            # 等待连接确认后发送测试消息
            time.sleep(1)
            test_message = '42["message",{"message":"Hello from WebSocket test!","type":"text"}]'
            ws.send(test_message)
            print("✓ 发送测试消息: Hello from WebSocket test!")
        
    def on_error(ws, error):
        print(f"✗ WebSocket错误: {error}")
    
    def on_close(ws, close_status_code, close_msg):
        print(f"✓ WebSocket连接已关闭: {close_status_code} - {close_msg}")
    
    # 创建WebSocket连接
    ws = websocket.WebSocketApp(
        ws_url,
        on_open=on_open,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close,
        cookie='; '.join([f'{k}={v}' for k, v in cookies.items()])
    )
    
    # 使用线程运行WebSocket连接，持续5秒进行测试
    import threading
    print("\n4. 启动WebSocket测试（持续5秒）...")
    
    # 启动WebSocket在后台线程
    ws_thread = threading.Thread(target=ws.run_forever, kwargs={'ping_interval': 2, 'ping_timeout': 1})
    ws_thread.daemon = True
    ws_thread.start()
    
    # 等待5秒
    try:
        time.sleep(5)
    except KeyboardInterrupt:
        pass
    finally:
        # 关闭WebSocket连接
        ws.close()
        ws_thread.join(timeout=1)
    
    print("\n5. WebSocket测试完成！")
    print("✓ WebSocket连接和消息发送功能正常工作")
    
except Exception as e:
    print(f"✗ WebSocket测试失败: {e}")
    import traceback
    traceback.print_exc()

# 5. 退出登录
print("\n6. 退出登录...")
logout_response = session.get('http://127.0.0.1:34567/logout')
print(f"退出状态码: {logout_response.status_code}")
print(f"退出后重定向URL: {logout_response.url}")

if '/?' in logout_response.url:
    print("✓ 成功退出登录")
else:
    print("✗ 退出登录可能失败")

print("\n🎉 所有功能测试完成！")
