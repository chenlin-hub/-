import requests
import json
import socketio
import time
import threading

# 模拟客户端连接到聊天服务器并发送@音乐一下命令
def test_music_feature():
    print("测试@音乐一下功能...")
    
    # 1. 先登录获取会话
    login_url = 'http://localhost:34567/login'
    login_data = {
        'username': 'test_user',
        'password': '123456',
        'server_address': 'http://localhost:34567'
    }
    
    session = requests.Session()
    login_response = session.post(login_url, data=login_data, allow_redirects=False)
    
    if login_response.status_code != 302:
        print("❌ 登录失败")
        return False
    
    print("✅ 登录成功")
    
    # 2. 获取会话ID用于WebSocket连接
    cookies = login_response.cookies
    session_id = cookies.get('session')
    
    if not session_id:
        print("❌ 无法获取会话ID")
        return False
    
    # 3. 模拟WebSocket连接和消息发送
    print("\n正在连接WebSocket...")
    
    # 使用socketio-client连接
    sio = socketio.Client()
    
    received_music_message = False
    music_data = None
    
    @sio.event
    def connect():
        print("✅ WebSocket连接成功")
        # 发送@音乐一下命令
        sio.emit('message', {
            'message': '@音乐一下',
            'type': 'text'
        })
        print("✅ 已发送@音乐一下命令")
    
    @sio.event
    def message(data):
        nonlocal received_music_message, music_data
        
        print(f"\n收到消息: {json.dumps(data, ensure_ascii=False)}")
        
        if data and data.get('type') == 'music':
            received_music_message = True
            music_data = data
            print("✅ 收到音乐卡片消息")
            # 断开连接
            sio.disconnect()
    
    @sio.event
    def disconnect():
        print("❌ WebSocket连接断开")
    
    try:
        # 连接到WebSocket服务器
        sio.connect('http://localhost:34567', cookies={'session': session_id})
        
        # 等待消息或超时
        timeout = 10  # 10秒超时
        start_time = time.time()
        
        while not received_music_message and time.time() - start_time < timeout:
            time.sleep(0.5)
        
        if not received_music_message:
            print("❌ 超时：未收到音乐卡片消息")
            sio.disconnect()
            return False
        
        # 验证音乐数据
        if music_data and music_data.get('song_info'):
            song_info = music_data['song_info']
            print("\n音乐信息:")
            print(f"歌名: {song_info.get('name', '未知歌曲')}")
            print(f"歌手: {song_info.get('artist', '未知歌手')}")
            print(f"音乐URL: {song_info.get('url', '无')}")
            print(f"封面图片: {song_info.get('pic', '无')}")
            
            if all([song_info.get('name'), song_info.get('artist'), song_info.get('url')]):
                print("\n✅ @音乐一下功能测试成功！")
                return True
            else:
                print("\n❌ 音乐信息不完整")
                return False
        else:
            print("\n❌ 音乐数据格式不正确")
            return False
            
    except Exception as e:
        print(f"\n❌ WebSocket测试出错: {str(e)}")
        return False

if __name__ == '__main__':
    test_music_feature()