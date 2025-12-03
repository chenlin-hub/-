import requests
import json

# 模拟发送天气请求到服务器
def test_weather_request():
    url = "http://127.0.0.1:34567/socket.io/?EIO=4&transport=polling"
    
    # 创建一个会话
    session = requests.Session()
    
    # 建立连接
    response = session.get(url)
    print(f"连接状态: {response.status_code}")
    print(f"连接响应: {response.text[:100]}...")  # 只显示部分响应
    
    # 提取sid（会话ID）
    response_text = response.text
    if 'sid' in response_text:
        # 简单的sid提取（实际socket.io协议更复杂）
        import re
        sid_match = re.search(r'sid":"([^"]+)', response_text)
        if sid_match:
            sid = sid_match.group(1)
            print(f"获取到sid: {sid}")
            
            # 发送消息
            message_url = f"http://127.0.0.1:34567/socket.io/?EIO=4&transport=polling&t=test&sid={sid}"
            message_data = "42["send_message",{"message":"@天气北京"}]"
            
            print("\n发送天气请求...")
            response = session.post(message_url, data=message_data)
            print(f"消息发送状态: {response.status_code}")
            print(f"消息发送响应: {response.text}")

if __name__ == '__main__':
    test_weather_request()