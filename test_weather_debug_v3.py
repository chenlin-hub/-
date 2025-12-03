import requests
import json
from config.config import WEATHER_CONFIG

# 调试天气API返回的数据结构v3
url = WEATHER_CONFIG['api_url']
city = '北京'

params = {'city': city}
if WEATHER_CONFIG.get('api_key'):
    params['key'] = WEATHER_CONFIG['api_key']
    params['appid'] = WEATHER_CONFIG['api_key']
    params['token'] = WEATHER_CONFIG['api_key']

response = requests.get(url, params=params, timeout=10)

if response.status_code == 200:
    data = response.json()
    
    print("调试信息v3：")
    print("=" * 50)
    
    # 检查完整的data结构
    print(f"顶层键: {list(data.keys())}")
    print(f"code: {data.get('code')}")
    print(f"msg: {data.get('msg')}")
    
    if 'data' in data:
        print(f"\ndata中的键: {list(data['data'].keys())}")
        print(f"城市: {data['data'].get('city')}")
        
        # 检查嵌套的data列表
        if 'data' in data['data']:
            nested_data = data['data']['data']
            print(f"\ndata['data']['data']是一个列表，长度为: {len(nested_data)}")
            
            # 打印第一个列表项
            if nested_data:
                first_item = nested_data[0]
                print(f"\n第一个列表项的类型: {type(first_item)}")
                if isinstance(first_item, dict):
                    print(f"第一个列表项的键: {list(first_item.keys())}")
                    print(f"第一个列表项的内容: {first_item}")

    print("\n打印完整响应的前500个字符：")
    print(json.dumps(data, ensure_ascii=False)[:500] + "...")
