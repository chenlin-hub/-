import requests
import json
from config.config import WEATHER_CONFIG

# 查看API返回的完整数据结构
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
    
    print("完整API响应结构：")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    
    # 特别检查forecast数组
    if 'data' in data and 'forecast' in data['data']:
        print("\n\nforecast数组结构：")
        for i, forecast in enumerate(data['data']['forecast']):
            print(f"\n第{i+1}个forecast项：")
            for key, value in forecast.items():
                print(f"  {key}: {value}")
else:
    print(f'API请求失败，状态码: {response.status_code}')
    print(f'API响应内容: {response.text}')
