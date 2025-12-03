from flask import Flask, render_template, request, redirect, url_for, session, Response
from flask_socketio import SocketIO, join_room, leave_room, emit
import json
import datetime
import os
import threading
import time

# 导入配置
from config.config import WEBSOCKET_SERVERS, FIXED_PASSWORD, APP_CONFIG, OPENAI_CONFIG, WEATHER_CONFIG

# 导入OpenAI
from openai import OpenAI

# 初始化OpenAI客户端
client = OpenAI(
    api_key=OPENAI_CONFIG['api_key'],
    base_url=OPENAI_CONFIG.get('base_url')  # 使用配置的API URL
)

# 创建Flask应用
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'

# 初始化SocketIO
socketio = SocketIO(app, cors_allowed_origins='*', async_mode='threading')

# 全局变量
users = {}
rooms = {
    'general': {'name': '综合聊天', 'users': {}},
    'tech': {'name': '技术交流', 'users': {}},
    'game': {'name': '游戏开黑', 'users': {}},
    'music': {'name': '音乐分享', 'users': {}},
    'movie': {'name': '电影讨论', 'users': {}}
}

# AI助手名称
AI_ASSISTANT_NAME = '@小成'
AI_ASSISTANT_NAME_LI = '@成小理'

# 路由 - 登录页面
@app.route('/')
def login():
    return render_template('login.html', servers=WEBSOCKET_SERVERS)

# 路由 - 验证登录
@app.route('/login', methods=['POST'])
def do_login():
    username = request.form.get('username')
    password = request.form.get('password')
    server = request.form.get('server')
    
    # 验证输入
    if not username or not password or not server:
        return redirect(url_for('login', error='请填写所有必填字段'))
    
    # 验证密码
    if password != FIXED_PASSWORD:
        return redirect(url_for('login', error='密码错误'))
    
    # 保存用户会话
    session['username'] = username
    session['server'] = server
    
    # 解析房间信息
    room = 'general'  # 默认房间
    if 'room=' in server:
        room = server.split('room=')[1]
    
    session['room'] = room
    
    return redirect(url_for('chat'))

# 路由 - 聊天室页面
@app.route('/chat')
def chat():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    return render_template('chat.html', 
                          username=session['username'],
                          room=rooms.get(session['room'], rooms['general']),
                          servers=WEBSOCKET_SERVERS)

# 路由 - 退出登录
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# WebSocket事件处理

# 连接事件
@socketio.on('connect')
def handle_connect():
    if 'username' not in session:
        return False
    
    username = session['username']
    room = session['room']
    
    # 记录用户连接信息
    users[request.sid] = {
        'username': username,
        'room': room
    }
    
    # 添加用户到房间
    join_room(room)
    rooms[room]['users'][username] = request.sid
    
    # 发送欢迎消息
    welcome_msg = {
        'type': 'system',
        'message': f'{username} 加入了聊天室',
        'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
    }
    
    # 广播欢迎消息给房间内所有用户
    emit('message', welcome_msg, room=room)
    
    # 更新房间用户列表
    update_user_list(room)

# 断开连接事件
@socketio.on('disconnect')
def handle_disconnect():
    if request.sid not in users:
        return
    
    username = users[request.sid]['username']
    room = users[request.sid]['room']
    
    # 从房间移除用户
    leave_room(room)
    if username in rooms[room]['users']:
        del rooms[room]['users'][username]
    
    # 从全局用户列表移除
    del users[request.sid]
    
    # 发送离开消息
    leave_msg = {
        'type': 'system',
        'message': f'{username} 离开了聊天室',
        'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
    }
    
    # 广播离开消息给房间内所有用户
    emit('message', leave_msg, room=room)
    
    # 更新房间用户列表
    update_user_list(room)

# 处理AI助手对话的函数
def process_ai_chat(message, username, room, assistant_name=AI_ASSISTANT_NAME):
    try:
        # 移除@小成或@成小理前缀
        content = message.replace(assistant_name, '', 1).strip()
        
        # 发送正在回复的提示
        thinking_msg = {
            'type': 'system',
            'message': f'{assistant_name} 正在思考...',
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
        }
        socketio.emit('message', thinking_msg, room=room)
        
        # 根据不同的助手名称设置不同的系统提示
        if assistant_name == AI_ASSISTANT_NAME_LI:
            system_prompt = "你是一个名为'成小理'的AI助手，能够与用户进行自然、流畅的对话，解答各种问题，提供帮助和信息。你可以讨论任何话题，包括但不限于学习、生活、科技、文化等方面，回答要友好、准确、有帮助。"
        else:
            system_prompt = "你是一个名为'小成'的AI助手，友好、乐于助人，回答简洁明了。"
        
        try:
            # 调用OpenAI API获取回复（流式响应）
            completion = client.chat.completions.create(
                model=OPENAI_CONFIG['model'],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": content}
                ],
                temperature=OPENAI_CONFIG['temperature'],
                max_tokens=OPENAI_CONFIG['max_tokens'],
                stream=True  # 启用流式响应
            )
            
            # 处理流式响应
            response_content = ""
            response_id = f"ai_{datetime.datetime.now().timestamp()}"
            
            # 发送初始响应消息
            initial_msg = {
                'type': 'ai',
                'id': response_id,
                'username': assistant_name,
                'message': '',
                'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                'is_streaming': True
            }
            socketio.emit('message', initial_msg, room=room)
            
            # 逐块接收响应
            for chunk in completion:
                if chunk.choices[0].delta and chunk.choices[0].delta.content:
                    response_content += chunk.choices[0].delta.content
                    
                    # 发送更新的响应
                    update_msg = {
                        'type': 'ai_update',
                        'id': response_id,
                        'message': response_content,
                        'is_streaming': True
                    }
                    socketio.emit('message', update_msg, room=room)
                    
                    # 短暂延迟，模拟自然的打字效果
                    time.sleep(0.05)
        except Exception as e:
            # API调用失败时使用模拟响应
            print(f"OpenAI API调用失败: {e}")
            import traceback
            traceback.print_exc()
            response_content = ""
            response_id = f"ai_{datetime.datetime.now().timestamp()}"
            
            # 发送初始响应消息
            initial_msg = {
                'type': 'ai',
                'id': response_id,
                'username': assistant_name,
                'message': '',
                'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                'is_streaming': True
            }
            socketio.emit('message', initial_msg, room=room)
            
            # 根据问题内容生成不同的模拟响应
            content_lower = content.lower()
            
            # 问候类问题
            if any(greet in content_lower for greet in ['你好', 'hello', 'hi', '嗨']):
                mock_response = "你好！我是成小理，很高兴能和你聊天。有什么问题或话题你想和我讨论吗？我会尽力提供有用的信息和帮助。"
            # 天气类问题
            elif any(weather in content_lower for weather in ['天气', '温度', '下雨', '晴天']):
                mock_response = "关于天气情况，我建议你查看当地的天气预报应用或网站，它们能提供最准确的实时天气信息。如果你想了解如何查看天气预报，我可以为你提供一些建议。"
            # AI类问题
            elif any(ai in content_lower for ai in ['人工智能', 'ai', '机器学习', '深度学习']):
                mock_response = "人工智能（AI）是计算机科学的一个分支，致力于让机器模拟人类的智能行为。它包括机器学习、深度学习等技术，应用于语音识别、图像分类、自动驾驶等领域。AI正在改变我们的生活方式和工作方式。"
            # 书籍推荐类问题
            elif any(book in content_lower for book in ['书', '推荐', '阅读', '好书']):
                mock_response = "我推荐你阅读《百年孤独》（加西亚·马尔克斯），这是一部魔幻现实主义的经典之作。如果你喜欢科技类书籍，可以看看《未来简史》（尤瓦尔·赫拉利）。当然，选择书籍还要根据你的兴趣爱好来决定。"
            # 编程类问题
            elif any(code in content_lower for code in ['编程', 'python', 'java', 'c++', '学习编程']):
                mock_response = "学习编程可以从Python开始，它语法简洁易懂，适合初学者。你可以通过在线教程、视频课程和实践项目来学习。推荐的学习资源包括：Python官方文档、Codecademy、Coursera等平台的编程课程。"
            # 成都理工大学相关问题
            elif any(cdut in content_lower for cdut in ['成都理工大学', '成理', '学校', '历史', '专业', '招生']):
                mock_response = "成都理工大学是一所位于中国四川省成都市的综合性大学，成立于1956年。学校以地质、能源、资源科学、核技术、环境科学等为优势学科，是中国地球科学领域的重要研究机构之一。学校现有多个校区，在校学生超过3万人。"
            # 其他问题
            else:
                mock_response = "这是一个有趣的问题！由于我当前的API连接有限，我无法为你提供详细的回答。不过，我可以给你一些基本的思路：你可以尝试搜索相关资料，或者咨询专业人士。如果你有其他问题，我很乐意继续为你提供帮助。"
            
            # 逐字发送模拟响应
            for char in mock_response:
                response_content += char
                
                # 发送更新的响应
                update_msg = {
                    'type': 'ai_update',
                    'id': response_id,
                    'message': response_content,
                    'is_streaming': True
                }
                socketio.emit('message', update_msg, room=room)
                
                # 短暂延迟，模拟自然的打字效果
                time.sleep(0.05)
        
        # 发送最终响应
        final_msg = {
            'type': 'ai_update',
            'id': response_id,
            'message': response_content,
            'is_streaming': False
        }
        socketio.emit('message', final_msg, room=room)
        
    except Exception as e:
        # 发送错误消息
        print(f"处理AI聊天时出错: {e}")
        import traceback
        traceback.print_exc()
        error_msg = {
            'type': 'system',
            'message': f'{assistant_name} 暂时无法回复，请稍后再试。错误: {str(e)}',
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
        }
        socketio.emit('message', error_msg, room=room)

# 接收消息事件
@socketio.on('message')
def handle_message(data):
    if request.sid not in users:
        return
    
    username = users[request.sid]['username']
    room = users[request.sid]['room']
    
    # 处理消息内容
    message = data.get('message', '')
    message_type = data.get('type', 'text')
    
    # 检查是否是@电影命令
    if message.startswith('@电影'):
        # 发送用户的@电影消息
        user_msg = {
            'type': 'text',
            'username': username,
            'message': message,
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
        }
        emit('message', user_msg, room=room)
        
        # 解析URL
        try:
            parts = message.split(' ', 1)
            if len(parts) > 1:
                url = parts[1].strip()
                # 检查URL格式
                if url.startswith('http://') or url.startswith('https://'):
                    # 生成解析后的iframe URL
                    import urllib.parse
                    jx_server = 'https://jx.m3u8.tv/jiexi/?url='
                    iframe_url = f'{jx_server}{urllib.parse.quote(url)}'
                    
                    # 创建电影消息数据
                    movie_msg = {
                        'type': 'movie',
                        'username': '@电影',
                        'message': iframe_url,
                        'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                        'original_url': url
                    }
                    emit('message', movie_msg, room=room)
                else:
                    # URL格式不正确
                    error_msg = {
                        'type': 'command',
                        'command': message,
                        'username': '@电影',
                        'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                        'response': 'URL格式不正确，请提供以http://或https://开头的链接'
                    }
                    emit('message', error_msg, room=room)
            else:
                # 缺少URL
                error_msg = {
                    'type': 'command',
                    'command': message,
                    'username': '@电影',
                    'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                    'response': '请提供电影URL，格式：@电影 [url]'
                }
                emit('message', error_msg, room=room)
        except Exception as e:
            # 处理异常
            error_msg = {
                'type': 'command',
                'command': message,
                'username': '@电影',
                'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                'response': f'处理失败：{str(e)}'
            }
            emit('message', error_msg, room=room)
    # 检查是否是@新闻命令
    elif message.startswith('@新闻'):
        # 发送用户的@新闻消息
        user_msg = {
            'type': 'text',
            'username': username,
            'message': message,
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
        }
        emit('message', user_msg, room=room)
        
        try:
            # 调用新闻API
            import requests
            import json
            
            api_url = "https://api.yujn.cn/api/new.php"
            
            response = requests.get(api_url, timeout=10)
            
            if response.status_code == 200:
                # 解析API响应
                data = response.json()
                
                # 检查API响应是否成功
                if 'code' in data and data['code'] == 200:
                    # 解析新闻数据
                    news_list = data.get('data', [])
                    
                    if isinstance(news_list, list) and news_list:
                        # 发送第一条新闻作为示例
                        news_item = news_list[0]
                        
                        # 转换为前端需要的格式
                        formatted_news = {
                            'title': news_item.get('title', '--'),
                            'brief': news_item.get('brief', '--'),
                            'image': news_item.get('image', ''),
                            'url': news_item.get('url', ''),
                            'time': news_item.get('time', '')
                        }
                        
                        # 创建新闻消息数据
                        news_msg = {
                            'type': 'news',
                            'username': '@新闻',
                            'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                            'news_info': formatted_news
                        }
                        emit('message', news_msg, room=room)
                    else:
                        # 没有新闻数据
                        error_msg = {
                            'type': 'command',
                            'command': message,
                            'username': '@新闻',
                            'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                            'response': '当前没有可用的新闻数据'
                        }
                        emit('message', error_msg, room=room)
                else:
                    # API调用失败
                    error_msg = {
                        'type': 'command',
                        'command': message,
                        'username': '@新闻',
                        'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                        'response': f'获取新闻信息失败：{data.get("msg", "未知错误")}'
                    }
                    emit('message', error_msg, room=room)
            else:
                # 请求失败
                error_msg = {
                    'type': 'command',
                    'command': message,
                    'username': '@新闻',
                    'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                    'response': f'API请求失败，状态码：{response.status_code}'
                }
                emit('message', error_msg, room=room)
        except Exception as e:
            # 处理异常
            import traceback
            traceback.print_exc()
            error_msg = {
                'type': 'command',
                'command': message,
                'username': '@新闻',
                'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                'response': f'处理失败：{str(e)}'
            }
            emit('message', error_msg, room=room)
    
    # 检查是否是@天气命令
    elif message.startswith('@天气'):
        # 发送用户的@天气消息
        user_msg = {
            'type': 'text',
            'username': username,
            'message': message,
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
        }
        emit('message', user_msg, room=room)
        
        # 处理天气查询
        try:
            # 解析城市名（必填）
            city = ''
            
            # 支持多种分隔符：空格、中文逗号、英文逗号
            if ' ' in message:
                parts = message.split(' ', 1)
                city = parts[1].strip()
            elif '，' in message:
                parts = message.split('，', 1)
                city = parts[1].strip()
            elif ',' in message:
                parts = message.split(',', 1)
                city = parts[1].strip()
            
            # 验证城市名
            if not city:
                error_msg = {
                    'type': 'command',
                    'command': message,
                    'username': '@天气',
                    'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                    'response': '请提供城市名称，格式：@天气 城市名（支持空格、中文逗号或英文逗号分隔）'
                }
                emit('message', error_msg, room=room)
                return
            
            # 调用天气API
            import requests
            import json
            
            # 使用配置文件中的天气API
            api_url = WEATHER_CONFIG['api_url']
            params = {
                'city': city,
                'key': WEATHER_CONFIG['api_key']
            }
            
            headers = {
                'User-Agent': 'xiaoxiaoapi/1.0.0'
            }
            
            response = requests.get(api_url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                # 解析API响应
                data = response.json()
                
                # 检查API响应是否成功
                if 'code' in data and data['code'] == 200:
                    # 解析天气数据 - 正确的数据结构
                    main_data = data.get('data', {})
                    
                    # 获取小时预报列表
                    hourly_list = main_data.get('data', [])
                    real_time_data = {}
                    
                    if isinstance(hourly_list, list) and hourly_list:
                        # 获取第一个小时预报作为实时天气
                        real_time_data = hourly_list[0]
                        
                    # 获取城市信息（从响应中提取或使用用户输入）
                    city_name = city
                    
                    # 转换为前端需要的格式
                    formatted_weather = {
                        'city': city_name,
                        'date': datetime.datetime.now().strftime('%Y-%m-%d'),
                        'weather': real_time_data.get('weather', '--'),
                        'description': real_time_data.get('description', real_time_data.get('weather', '')),
                        'temperature': real_time_data.get('temperature', '--'),
                        'humidity': real_time_data.get('humidity', '--').replace('%', ''),  # 移除百分号
                        'wind_direction': real_time_data.get('wind_dir', '--'),
                        'wind_power': real_time_data.get('wind_speed', '--').replace('m/s', '') if 'wind_speed' in real_time_data else '--',
                        'pressure': real_time_data.get('pressure', '--').replace('hPa', '').strip()  # 移除hPa
                    }
                    
                    # 创建天气消息数据
                    weather_msg = {
                        'type': 'weather',
                        'username': '@天气',
                        'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                        'weather_info': formatted_weather
                    }
                    emit('message', weather_msg, room=room)
                else:
                    # API调用失败
                    error_msg = {
                        'type': 'command',
                        'command': message,
                        'username': '@天气',
                        'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                        'response': f'获取天气信息失败：{data.get("msg", "未知错误")}'
                    }
                    emit('message', error_msg, room=room)
            else:
                # 请求失败
                error_msg = {
                    'type': 'command',
                    'command': message,
                    'username': '@天气',
                    'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                    'response': f'API请求失败，状态码：{response.status_code}'
                }
                emit('message', error_msg, room=room)
        except Exception as e:
            # 处理异常
            import traceback
            traceback.print_exc()
            error_msg = {
                'type': 'command',
                'command': message,
                'username': '@天气',
                'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                'response': f'获取天气信息时发生错误：{str(e)}'
            }
            emit('message', error_msg, room=room)
    # 检查是否是@音乐一下命令
    elif message.startswith('@音乐一下'):
        # 发送用户的@音乐一下消息
        user_msg = {
            'type': 'text',
            'username': username,
            'message': message,
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
        }
        emit('message', user_msg, room=room)
        
        # 处理音乐查询
        try:
            # 解析歌曲名（可选）
            parts = message.split(' ', 1)
            song_name = ''
            if len(parts) > 1:
                song_name = parts[1].strip()
            
            # 调用音乐API
            import requests
            import json
            import time
            
            # 定义音乐API列表，包含多个备用源
            MUSIC_APIS = {
                'search': [
                    {'url': 'https://v2.xxapi.cn/api/kugousearch', 'params': {'keyword': '{song_name}'}},
                    {'url': 'https://v2.xxapi.cn/api/qqsearch', 'params': {'keyword': '{song_name}'}},
                ],
                'random': [
                    {'url': 'https://v2.xxapi.cn/api/randomkuwo', 'params': {}},
                    {'url': 'https://v2.xxapi.cn/api/randomqq', 'params': {}},
                    {'url': 'https://v2.xxapi.cn/api/randomnetease', 'params': {}}
                ]
            }
            
            # 定义获取有效音乐数据的函数
            def get_valid_music_data(api_list, max_retries=5):
                for api in api_list:
                    # 替换参数中的占位符
                    params = {k: v.replace('{song_name}', song_name) if isinstance(v, str) else v for k, v in api['params'].items()}
                    
                    for attempt in range(max_retries):
                        try:
                            response = requests.get(api['url'], params=params, timeout=15)
                            if response.status_code == 200:
                                try:
                                    data = response.json()
                                    if 'code' in data and data['code'] == 200:
                                        song_data = data.get('data', {})
                                        # 增强验证：确保url存在且不为空字符串
                                        if song_data and isinstance(song_data.get('url'), str) and song_data.get('url').strip():
                                            return song_data
                                except json.JSONDecodeError:
                                    pass
                            time.sleep(1)  # 重试间隔
                        except requests.RequestException:
                            continue
                return None
            
            song_data = None
            
            # 首先根据是否有歌曲名选择不同的API策略
            if song_name:
                # 使用搜索API列表
                search_apis = MUSIC_APIS['search']
                song_data = get_valid_music_data(search_apis)
                
                # 如果搜索API失败或返回无效数据，尝试使用随机推荐API列表
                if not song_data:
                    random_apis = MUSIC_APIS['random']
                    song_data = get_valid_music_data(random_apis)
            else:
                # 直接使用随机推荐API列表
                random_apis = MUSIC_APIS['random']
                song_data = get_valid_music_data(random_apis)
            
            # 检查是否获取到有效的音乐数据
            if song_data and isinstance(song_data.get('url'), str) and song_data.get('url').strip():
                # 创建音乐消息数据
                music_msg = {
                    'type': 'music',
                    'username': '@音乐一下',
                    'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                    'song_info': {
                        'name': song_data.get('name', '未知歌曲'),
                        'artist': song_data.get('singer', '未知歌手'),
                        'url': song_data.get('url', ''),
                        'pic': song_data.get('image', '')
                    }
                }
                emit('message', music_msg, room=room)
                
                # 如果是从搜索切换到随机推荐，添加提示消息
                if song_name and not (api_url.endswith('kugousearch')):
                    hint_msg = {
                        'type': 'command',
                        'command': message,
                        'username': '@音乐一下',
                        'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                        'response': f'搜索参数可能有问题，为您推荐一首随机歌曲。\n使用方法：\n@音乐一下 - 随机推荐歌曲\n@音乐一下 歌曲名 - 搜索指定歌曲'
                    }
                    emit('message', hint_msg, room=room)
            else:
                # 未找到有效音乐数据
                error_msg = {
                    'type': 'command',
                    'command': message,
                    'username': '@音乐一下',
                    'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                    'response': '未找到有效音乐数据，请稍后重试'
                }
                emit('message', error_msg, room=room)
                return
                
        except requests.RequestException as e:
            # 网络请求异常
            error_msg = {
                'type': 'command',
                'command': message,
                'username': '@音乐一下',
                'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                'response': f'网络请求失败：{str(e)}'
            }
            emit('message', error_msg, room=room)
        except Exception as e:
            # 其他异常
            import traceback
            traceback.print_exc()
            error_msg = {
                'type': 'command',
                'command': message,
                'username': '@音乐一下',
                'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
                'response': f'处理失败：{str(e)}'
            }
            emit('message', error_msg, room=room)
    
    # 检查是否是其他特殊命令
    elif message.startswith('@') and not (message.startswith(AI_ASSISTANT_NAME) or message.startswith(AI_ASSISTANT_NAME_LI)):
        # 处理其他@功能（预留接口）
        message_data = {
            'type': 'command',
            'command': message,
            'username': username,
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S'),
            'response': '功能正在建设中'
        }
        emit('message', message_data, room=room)
    
    else:
        # 普通消息
        message_data = {
            'type': message_type,
            'username': username,
            'message': message,
            'timestamp': datetime.datetime.now().strftime('%H:%M:%S')
        }
        emit('message', message_data, room=room)

# 更新房间用户列表
@socketio.on('request_user_list')
def handle_request_user_list():
    if request.sid not in users:
        return
    
    room = users[request.sid]['room']
    update_user_list(room)

# 更新用户列表并发送给客户端
def update_user_list(room):
    user_list = list(rooms[room]['users'].keys())
    # 直接发送用户列表数组，而不是包含room和users的对象
    emit('user_list_update', {
        'users': rooms[room]['users']  # 发送完整的用户字典
    }, room=room)

# SSE响应路由
def sse_response(message, username, room, assistant_name):
    def generate():
        # 移除@小成或@成小理前缀
        content = message.replace(assistant_name, '', 1).strip()
        
        # 根据不同的助手名称设置不同的系统提示
        if assistant_name == AI_ASSISTANT_NAME_LI:
            system_prompt = "你是一个名为'成小理'的AI助手，能够与用户进行自然、流畅的对话，解答各种问题，提供帮助和信息。你可以讨论任何话题，包括但不限于学习、生活、科技、文化等方面，回答要友好、准确、有帮助。"
            # 模拟通用AI的响应
            mock_response = "你好！我是成小理，很高兴能和你聊天。有什么问题或话题你想和我讨论吗？我会尽力提供有用的信息和帮助。"
        else:
            system_prompt = "你是一个名为'小成'的AI助手，友好、乐于助人，回答简洁明了。"
            # 模拟@小成的响应
            mock_response = "你好！我是小成，一个友好的AI助手。有什么问题我可以帮你解答吗？"
        
        try:
            # 尝试调用OpenAI API获取回复（流式响应）
            completion = client.chat.completions.create(
                model=OPENAI_CONFIG['model'],
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": content}
                ],
                temperature=OPENAI_CONFIG['temperature'],
                max_tokens=OPENAI_CONFIG['max_tokens'],
                stream=True  # 启用流式响应
            )
            
            # 处理流式响应
            response_content = ""
            
            # 逐块接收响应
            for chunk in completion:
                if chunk.choices[0].delta and chunk.choices[0].delta.content:
                    response_content += chunk.choices[0].delta.content
                    
                    # 发送SSE事件
                    event_data = json.dumps({
                        'type': 'ai_update',
                        'username': assistant_name,
                        'message': response_content,
                        'is_streaming': True
                    })
                    yield f"data: {event_data}\n\n"
                    
                    # 短暂延迟，模拟自然的打字效果
                    time.sleep(0.05)
        except Exception as e:
            # API调用失败时使用模拟响应
            print(f"OpenAI API调用失败: {e}")
            response_content = ""
            
            # 逐字发送模拟响应
            for char in mock_response:
                response_content += char
                
                # 发送SSE事件
                event_data = json.dumps({
                    'type': 'ai_update',
                    'username': assistant_name,
                    'message': response_content,
                    'is_streaming': True
                })
                yield f"data: {event_data}\n\n"
                
                # 短暂延迟，模拟自然的打字效果
                time.sleep(0.05)
        
        # 发送最终响应
        final_event = json.dumps({
            'type': 'ai_update',
            'username': assistant_name,
            'message': response_content,
            'is_streaming': False
        })
        yield f"data: {final_event}\n\n"
        
    # 设置响应头
    headers = {
        'Content-Type': 'text/event-stream',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive'
    }
    
    return Response(generate(), headers=headers)

# SSE路由定义
@app.route('/sse/ai_chat')
def ai_chat_sse():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    room = session['room']
    message = request.args.get('message', '')
    assistant_name = request.args.get('assistant', AI_ASSISTANT_NAME)
    
    return sse_response(message, username, room, assistant_name)

# 启动应用
if __name__ == '__main__':
    # 使用Socket.IO启动应用
    socketio.run(app, debug=APP_CONFIG['debug'], host='0.0.0.0', port=34567)
