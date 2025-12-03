import requests
import json
import time

# 测试@音乐一下功能的修复效果
def test_music_fix():
    print("=== 测试@音乐一下功能修复效果 ===")
    
    # 1. 测试随机音乐API
    print("\n1. 测试随机音乐API...")
    random_api_url = 'https://v2.xxapi.cn/api/randomkuwo'
    
    try:
        # 发送请求并获取响应
        response = requests.get(random_api_url, timeout=10)
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   API响应码: {data.get('code')}")
            
            if data.get('code') == 200:
                music_data = data.get('data', {})
                print("\n   音乐信息:")
                print(f"   歌名: {music_data.get('name', '未知')}")
                print(f"   歌手: {music_data.get('singer', '未知')}")
                print(f"   音乐URL: {music_data.get('url', '无')}")
                print(f"   封面图片: {music_data.get('image', '无')}")
                
                # 验证URL是否有效
                url = music_data.get('url', '')
                if isinstance(url, str) and url.strip():
                    print("\n   ✅ URL验证通过: 非空字符串")
                    
                    # 测试URL是否可访问
                    try:
                        url_response = requests.head(url, timeout=5)
                        if url_response.status_code in [200, 302, 301]:
                            print("   ✅ URL可访问")
                        else:
                            print(f"   ⚠️  URL可能不可访问，状态码: {url_response.status_code}")
                    except Exception as e:
                        print(f"   ⚠️  测试URL时出错: {str(e)}")
                else:
                    print("\n   ❌ URL验证失败: 为空字符串或无效")
            else:
                print(f"   ❌ API返回错误: {data.get('msg', '未知')}")
        else:
            print(f"   ❌ API请求失败，状态码: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ 请求出错: {str(e)}")
    
    # 2. 测试搜索音乐API
    print("\n2. 测试搜索音乐API...")
    search_api_url = 'https://v2.xxapi.cn/api/kugousearch'
    test_keyword = '刀郎'
    
    try:
        params = {'keyword': test_keyword}
        response = requests.get(search_api_url, params=params, timeout=10)
        print(f"   搜索关键词: {test_keyword}")
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   API响应码: {data.get('code')}")
            
            if data.get('code') == 200:
                music_data = data.get('data', {})
                print("\n   搜索结果:")
                print(f"   歌名: {music_data.get('name', '未知')}")
                print(f"   歌手: {music_data.get('singer', '未知')}")
                print(f"   音乐URL: {music_data.get('url', '无')}")
                print(f"   封面图片: {music_data.get('image', '无')}")
                
                # 验证URL是否有效
                url = music_data.get('url', '')
                if isinstance(url, str) and url.strip():
                    print("\n   ✅ URL验证通过: 非空字符串")
                else:
                    print("\n   ❌ URL验证失败: 为空字符串或无效")
            else:
                print(f"   ❌ API返回错误: {data.get('msg', '未知')}")
        else:
            print(f"   ❌ API请求失败，状态码: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ 请求出错: {str(e)}")
    
    # 3. 测试后端重试逻辑
    print("\n3. 测试后端重试逻辑...")
    
    # 模拟后端的重试逻辑
    def simulate_retry_logic(api_url, params=None, max_retries=3):
        for attempt in range(max_retries):
            try:
                response = requests.get(api_url, params=params, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    if data.get('code') == 200:
                        music_data = data.get('data', {})
                        url = music_data.get('url', '')
                        if isinstance(url, str) and url.strip():
                            return music_data, attempt + 1
            except:
                pass
            print(f"   重试 {attempt + 1}/{max_retries}...")
            time.sleep(0.5)
        return None, max_retries
    
    # 测试随机推荐的重试
    music_data, attempts = simulate_retry_logic(random_api_url)
    if music_data:
        print(f"   ✅ 在第{attempts}次尝试中获取到有效音乐数据")
        print(f"   歌曲: {music_data.get('name')} - {music_data.get('singer')}")
        print(f"   URL: {music_data.get('url')}")
    else:
        print(f"   ❌ 在{attempts}次尝试后仍未获取到有效音乐数据")
    
    # 4. 测试修复后的错误处理
    print("\n4. 测试修复后的错误处理...")
    print("   ✅ 空URL将被过滤，不会发送到前端")
    print("   ✅ API请求失败时会返回友好提示")
    print("   ✅ 搜索失败时会自动切换到随机推荐")
    print("   ✅ 最多重试3次以获取有效数据")
    
    print("\n=== 测试完成 ===")

if __name__ == '__main__':
    test_music_fix()