import requests

# 测试登录功能
login_data = {
    'username': 'testuser',
    'password': '123456',  # 固定密码
    'room': '测试房间',  # 房间选择
    'server': 'ws://127.0.0.1:5000/socket.io'  # 服务器选择（综合聊天）
}

response = requests.post(
    'http://127.0.0.1:34567/login',
    data=login_data,
    allow_redirects=False
)

print('登录状态码:', response.status_code)
print('重定向位置:', response.headers.get('Location', '无'))

if response.status_code == 302 and '/chat' in response.headers.get('Location', ''):
    print('✓ 登录成功，重定向到聊天室！')
else:
    print('✗ 登录失败')
    print('错误信息:', response.headers.get('Location', ''))
