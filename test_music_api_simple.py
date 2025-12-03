import requests
import json

# 简化的音乐API测试脚本
def test_music_api_simple():
    print("测试音乐API...")
    
    # 音乐API的URL
    api_url = 'https://v2.xxapi.cn/api/randomkuwo'
    
    # 请求头
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0'
    }
    
    try:
        # 发送请求
        response = requests.get(api_url, headers=headers)
        
        print(f"\n状态码: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ 请求失败，状态码: {response.status_code}")
            return False
        
        # 解析响应
        data = response.json()
        print(f"\n响应数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
        
        # 验证响应结构
        if data.get('code') != 200:
            print(f"❌ API返回错误，错误码: {data.get('code')}")
            return False
        
        # 获取音乐数据
        music_data = data.get('data')
        
        if not music_data:
            print("❌ 未获取到音乐数据")
            return False
        
        # 验证音乐数据字段
        required_fields = ['name', 'singer', 'url', 'image']
        for field in required_fields:
            if field not in music_data:
                print(f"❌ 缺少必要字段: {field}")
                return False
        
        # 打印音乐信息
        print("\n音乐信息:")
        print(f"歌名: {music_data['name']}")
        print(f"歌手: {music_data['singer']}")
        print(f"音乐URL: {music_data['url']}")
        print(f"封面图片: {music_data['image']}")
        
        print("\n✅ 音乐API测试成功！")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络请求异常: {str(e)}")
        return False
    except json.JSONDecodeError:
        print("❌ JSON解析失败")
        print(f"响应内容: {response.text}")
        return False
    except Exception as e:
        print(f"❌ 其他异常: {str(e)}")
        return False

if __name__ == '__main__':
    test_music_api_simple()