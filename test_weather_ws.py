import socketio
import time

# 创建SocketIO客户端
sio = socketio.Client()

# 连接事件
@sio.event
def connect():
    print('Connected to server')
    # 登录
    sio.emit('login', {'username': 'test_user', 'room': 'general'})
    
    # 等待登录完成
    time.sleep(1)
    
    # 发送天气查询消息
    print('Sending weather query...')
    sio.emit('message', {'message': '@天气 北京'})

# 消息事件
@sio.event
def message(data):
    print('Received message:', data)
    
    # 如果收到天气信息，断开连接
    if data.get('type') == 'weather' or data.get('type') == 'command':
        print('Weather test completed')
        sio.disconnect()

# 连接到服务器
try:
    sio.connect('http://localhost:34567')
    sio.wait()
except Exception as e:
    print(f'Connection failed: {e}')
