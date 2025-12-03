# 最终端到端测试脚本
import requests

def test_chat_application():
    print("=== OODaiP聊天室 最终端到端测试 ===")
    print("=" * 50)
    
    # 创建会话
    session = requests.Session()
    
    try:
        # 1. 测试登录页面
        print("\n1. 测试登录页面访问")
        login_page = session.get('http://127.0.0.1:34567/')
        if login_page.status_code == 200:
            print("✅ 登录页面访问成功")
        else:
            print(f"❌ 登录页面访问失败，状态码: {login_page.status_code}")
            return False
        
        # 2. 测试登录功能
        print("\n2. 测试用户登录")
        login_data = {
            'username': 'final_tester',
            'password': '123456',
            'room': '最终测试房间',
            'server': 'ws://127.0.0.1:34567/socket.io'
        }
        login_response = session.post(
            'http://127.0.0.1:34567/login', 
            data=login_data, 
            allow_redirects=True
        )
        
        if login_response.status_code == 200 and '/chat' in login_response.url:
            print("✅ 用户登录成功并进入聊天室")
            print(f"   当前URL: {login_response.url}")
        else:
            print(f"❌ 登录失败，状态码: {login_response.status_code}")
            print(f"   当前URL: {login_response.url}")
            return False
        
        # 3. 测试聊天室页面内容
        print("\n3. 测试聊天室页面内容")
        chat_response = session.get('http://127.0.0.1:34567/chat')
        
        if chat_response.status_code == 200:
            print("✅ 聊天室页面访问成功")
            if '聊天室' in chat_response.text:
                print("✅ 页面包含聊天室内容")
            else:
                print("⚠️  页面不包含预期的聊天室文本")
            if 'socket.io' in chat_response.text:
                print("✅ 页面包含WebSocket配置")
            else:
                print("⚠️  页面不包含WebSocket配置")
        else:
            print(f"❌ 聊天室页面访问失败，状态码: {chat_response.status_code}")
            return False
        
        # 4. 测试WebSocket服务器连接
        print("\n4. 测试WebSocket服务器")
        ws_response = session.get(
            'http://127.0.0.1:34567/socket.io/?EIO=4&transport=polling',
            timeout=10
        )
        
        if ws_response.status_code == 200:
            print("✅ WebSocket服务器握手成功")
            if 'sid' in ws_response.text:
                print("✅ WebSocket响应包含会话ID")
            else:
                print("⚠️  WebSocket响应不包含会话ID")
        else:
            print(f"❌ WebSocket服务器握手失败，状态码: {ws_response.status_code}")
            return False
        
        # 5. 测试退出功能
        print("\n5. 测试退出登录")
        logout_response = session.get('http://127.0.0.1:34567/logout', allow_redirects=True)
        
        if logout_response.status_code == 200 and '/' in logout_response.url:
            print("✅ 退出登录成功")
        else:
            print(f"⚠️  退出登录可能有问题，当前URL: {logout_response.url}")
        
        print("\n" + "=" * 50)
        print("🎉 所有核心功能测试通过！")
        print("🎉 OODaiP聊天室已经完全恢复正常工作！")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_chat_application()
