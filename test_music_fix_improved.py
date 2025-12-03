#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试改进后的音乐功能
测试多个API源和重试机制
"""

import requests
import json
import time

# 定义音乐API列表
MUSIC_APIS = {
    'search': [
        {'url': 'https://v2.xxapi.cn/api/kugousearch', 'params': {'keyword': '周杰伦'}},  # 搜索周杰伦的歌曲
        {'url': 'https://v2.xxapi.cn/api/qqsearch', 'params': {'keyword': '周杰伦'}},
    ],
    'random': [
        {'url': 'https://v2.xxapi.cn/api/randomkuwo', 'params': {}},
        {'url': 'https://v2.xxapi.cn/api/randomqq', 'params': {}},
        {'url': 'https://v2.xxapi.cn/api/randomnetease', 'params': {}}
    ]
}

def test_music_api(api_url, params=None):
    """测试单个音乐API是否能返回有效数据"""
    try:
        print(f"\n测试API: {api_url}")
        print(f"参数: {params}")
        
        response = requests.get(api_url, params=params, timeout=15)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"响应结果: {json.dumps(data, ensure_ascii=False, indent=2)}")
                
                if 'code' in data and data['code'] == 200:
                    song_data = data.get('data', {})
                    if song_data and isinstance(song_data.get('url'), str) and song_data.get('url').strip():
                        print(f"✅ 成功获取有效音乐数据: {song_data.get('name')} - {song_data.get('singer')}")
                        print(f"音乐URL: {song_data.get('url')}")
                        return True, song_data
                    else:
                        print(f"❌ 音乐数据无效或URL为空")
                else:
                    print(f"❌ API返回错误码: {data.get('code')}")
            except json.JSONDecodeError:
                print(f"❌ 无法解析JSON响应")
        else:
            print(f"❌ HTTP请求失败: {response.status_code}")
            
    except requests.RequestException as e:
        print(f"❌ 请求异常: {e}")
    except Exception as e:
        print(f"❌ 其他异常: {e}")
    
    return False, None

def test_api_list(api_list, max_retries=5):
    """测试API列表，直到找到有效数据或尝试完所有API"""
    for api in api_list:
        for attempt in range(max_retries):
            print(f"\n=== 尝试 {attempt + 1}/{max_retries}")
            success, song_data = test_music_api(api['url'], api['params'])
            if success:
                return True, song_data
            time.sleep(1)  # 重试间隔
    return False, None

def main():
    print("=" * 50)
    print("测试改进后的音乐功能")
    print("=" * 50)
    
    # 测试搜索API
    print("\n\n" + "=" * 30)
    print("测试搜索API")
    print("=" * 30)
    search_success, search_song = test_api_list(MUSIC_APIS['search'])
    
    # 测试随机推荐API
    print("\n\n" + "=" * 30)
    print("测试随机推荐API")
    print("=" * 30)
    random_success, random_song = test_api_list(MUSIC_APIS['random'])
    
    # 总结
    print("\n\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    print(f"搜索API: {'✅ 成功' if search_success else '❌ 失败'}")
    print(f"随机推荐API: {'✅ 成功' if random_success else '❌ 失败'}")
    
    if search_success:
        print(f"\n搜索结果示例:")
        print(f"歌曲名: {search_song.get('name')}")
        print(f"歌手: {search_song.get('singer')}")
        print(f"URL: {search_song.get('url')}")
    
    if random_success:
        print(f"\n随机推荐示例:")
        print(f"歌曲名: {random_song.get('name')}")
        print(f"歌手: {random_song.get('singer')}")
        print(f"URL: {random_song.get('url')}")
    
    if search_success or random_success:
        print(f"\n🎉 测试通过: 至少有一个API返回有效音乐数据")
    else:
        print(f"\n❌ 测试失败: 所有API都未能返回有效音乐数据")

if __name__ == "__main__":
    main()