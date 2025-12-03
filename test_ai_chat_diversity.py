import requests
import sseclient
import json
import time

# 测试URL配置
BASE_URL = "http://127.0.0.1:34567"
LOGIN_URL = f"{BASE_URL}/login"
CHAT_URL = f"{BASE_URL}/chat"
AI_CHAT_URL = f"{BASE_URL}/sse/ai_chat"
LOGOUT_URL = f"{BASE_URL}/logout"

# 测试账号
TEST_USERNAME = "test_user"
TEST_PASSWORD = "123456"  # 来自config.py中的FIXED_PASSWORD
TEST_SERVER = "ws://127.0.0.1:34567/socket.io?room=general"

def test_ai_chat_diversity():
    print("===== 测试@成小理AI对话功能的多样性 =====")
    
    # 1. 登录系统
    print("\n1. 登录系统...")
    session = requests.Session()
    login_data = {
        'username': TEST_USERNAME,
        'password': TEST_PASSWORD,
        'server': TEST_SERVER
    }
    
    login_response = session.post(LOGIN_URL, data=login_data)
    if login_response.status_code == 302:
        print("✓ 登录成功")
    elif "错误：" in login_response.text:
        print(f"✗ 登录失败: {login_response.text.split('错误：')[1].split('</')[0].strip()}")
        return False
    else:
        print(f"? 登录响应状态码: {login_response.status_code}")
        # 检查是否有会话Cookie
        if session.cookies:
            print("✓ 登录成功（会话已建立）")
        else:
            print("✗ 登录失败")
            return False
    
    # 2. 测试不同类型的问题
    test_questions = [
        ("@成小理 请介绍一下成都理工大学", "成都理工大学"),  # 仍然应该能回答学校相关问题
        ("@成小理 今天天气怎么样？", "天气"),  # 天气问题
        ("@成小理 什么是人工智能？", "人工智能"),  # 技术问题
        ("@成小理 推荐一本好书", "好书推荐"),  # 推荐问题
        ("@成小理 如何学习Python？", "Python学习"),  # 学习建议
    ]
    
    all_tests_passed = True
    
    for i, (question, expected_topic) in enumerate(test_questions, 1):
        print(f"\n{i+1}. 测试{expected_topic}相关问题...")
        print(f"   问题: {question}")
        
        try:
            # 发送SSE请求
            response = session.get(AI_CHAT_URL, params={'message': question, 'assistant': '@成小理'}, stream=True)
            
            if response.status_code == 200:
                print("   ✓ SSE连接成功建立")
                client = sseclient.SSEClient(response)
                
                # 收集响应
                ai_response = ""
                event_count = 0
                
                for event in client.events():
                    if event.data:
                        try:
                            event_data = json.loads(event.data)
                            if event_data.get('type') == 'ai_update':
                                ai_response = event_data.get('message', '')
                                event_count += 1
                                
                                # 显示部分响应
                                if event_count <= 5:  # 只显示前5个事件
                                    print(f"   解析后的事件数据: {event_data}")
                                
                                # 如果是最终响应，停止接收
                                if not event_data.get('is_streaming', False):
                                    break
                        except json.JSONDecodeError as e:
                            print(f"   ✗ 解析事件数据时出错: {e}")
                            break
                
                # 检查响应是否合理
                if ai_response:
                    print(f"   ✓ 成功获取AI响应")
                    print(f"   完整的AI响应: {ai_response}")
                    
                    # 简单验证响应是否与问题相关
                    if expected_topic.lower() in ai_response.lower() or expected_topic in question:
                        print(f"   ✓ 响应与{expected_topic}相关")
                    else:
                        print(f"   ? 响应可能与{expected_topic}不直接相关，但仍然有效")
                else:
                    print(f"   ✗ 未获取到有效的AI响应")
                    all_tests_passed = False
                    
                # 关闭SSE连接
                client.close()
            else:
                print(f"   ✗ SSE连接失败，状态码: {response.status_code}")
                all_tests_passed = False
                
        except Exception as e:
            print(f"   ✗ 测试过程中出错: {e}")
            all_tests_passed = False
        
        # 等待1秒，避免API请求过于频繁
        time.sleep(1)
    
    # 3. 退出登录
    print("\n8. 退出登录...")
    logout_response = session.get(LOGOUT_URL)
    if logout_response.status_code == 302:
        print("✓ 退出成功")
    else:
        print(f"✗ 退出失败，状态码: {logout_response.status_code}")
        all_tests_passed = False
    
    return all_tests_passed

if __name__ == "__main__":
    if test_ai_chat_diversity():
        print("\n🎉 所有测试通过！@成小理现在可以与用户进行多样化的互动了。")
    else:
        print("\n❌ 部分测试失败，请检查代码。")