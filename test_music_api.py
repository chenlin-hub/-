import requests
import json

# 测试音乐API
def test_music_api():
    # 测试随机音乐API
    random_api_url = 'https://v2.xxapi.cn/api/randomkuwo'
    
    try:
        response = requests.get(random_api_url, timeout=10)
        print(f"随机音乐API响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"API响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
            
            # 检查返回的数据结构
            if 'code' in data and data['code'] == 200:
                music_data = data.get('data', {})
                print(f"\n音乐信息:")
                print(f"歌名: {music_data.get('name', '未知歌曲')}")
                print(f"歌手: {music_data.get('singer', '未知歌手')}")
                print(f"音乐URL: {music_data.get('url', '无')}")
                print(f"封面图片: {music_data.get('image', '无')}")
                
                # 验证必要字段
                if all([music_data.get('name'), music_data.get('singer'), music_data.get('url')]):
                    print("\n✅ API返回了完整的音乐数据")
                    return True
                else:
                    print("\n❌ API返回的数据不完整")
                    return False
            else:
                print(f"\n❌ API请求失败: {data.get('msg', '未知错误')}")
                return False
        else:
            print(f"\n❌ API请求失败，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"\n❌ 请求出错: {str(e)}")
        return False

if __name__ == '__main__':
    print("测试@音乐一下功能的API...")
    test_music_api()