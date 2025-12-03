# 测试聊天室页面的可用性
import requests
from bs4 import BeautifulSoup

# 创建会话以便保持登录状态
session = requests.Session()

# 1. 首先登录系统
print("1. 开始登录测试...")
login_data = {
    'username': 'testuser',
    'password': '123456',
    'room': '测试房间',
    'server': 'ws://127.0.0.1:5000/socket.io'
}

login_response = session.post('http://127.0.0.1:34567/login', data=login_data, allow_redirects=False)
print(f"登录状态码: {login_response.status_code}")
print(f"重定向位置: {login_response.headers.get('Location', '无')}")

if login_response.status_code == 302 and login_response.headers.get('Location') == '/chat':
    print("✓ 登录成功")
    
    # 2. 访问聊天室页面
    print("\n2. 测试聊天室页面访问...")
    chat_response = session.get('http://127.0.0.1:34567/chat')
    print(f"聊天室页面状态码: {chat_response.status_code}")
    
    if chat_response.status_code == 200:
        print("✓ 聊天室页面访问成功")
        
        # 3. 检查页面内容
        print("\n3. 检查聊天室页面内容...")
        soup = BeautifulSoup(chat_response.text, 'html.parser')
        
        # 检查是否包含聊天室相关元素
        if '聊天室' in chat_response.text:
            print("✓ 页面包含'聊天室'文本")
        else:
            print("✗ 页面不包含'聊天室'文本")
        
        # 检查消息输入框
        message_input = soup.find('input', {'id': 'message-input'})
        if message_input:
            print("✓ 找到消息输入框")
        else:
            print("✗ 未找到消息输入框")
        
        # 检查WebSocket相关配置
        if 'socket.io' in chat_response.text:
            print("✓ 页面包含WebSocket配置")
        else:
            print("✗ 页面不包含WebSocket配置")
            
        # 4. 检查WebSocket服务器状态
        print("\n4. 检查WebSocket服务器状态...")
        try:
            # 尝试连接WebSocket服务器的HTTP端点（现在使用34567端口）
            ws_server_response = requests.get('http://127.0.0.1:34567/socket.io/?EIO=4&transport=polling')
            print(f"WebSocket服务器HTTP端点状态码: {ws_server_response.status_code}")
            if ws_server_response.status_code == 200:
                print("✓ WebSocket服务器正在运行")
            else:
                print("✗ WebSocket服务器响应异常")
        except requests.exceptions.ConnectionError:
            print("✗ WebSocket服务器连接失败，可能未运行")
            print("建议: 检查WebSocket服务器是否在端口34567上运行")
            
    else:
        print(f"✗ 聊天室页面访问失败，状态码: {chat_response.status_code}")
        print("可能的原因: 登录会话过期、权限问题或服务器错误")
        
else:
    print("✗ 登录失败")
    print(f"错误信息: {login_response.headers.get('Location', '无')}")
