import requests
import json
from config.config import WEATHER_CONFIG

# 调试天气API返回的数据结构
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
    
    print("调试信息：")
    print("=" * 50)
    
    # 检查data结构
    print(f"data中的键: {list(data['data'].keys())}")
    print(f"城市: {data['data'].get('city')}")
    
    # 检查forecast数组
    if 'forecast' in data['data']:
        print(f"\nforecast数组长度: {len(data['data']['forecast'])}")
        
        for i, forecast in enumerate(data['data']['forecast']):
            print(f"\n第{i+1}个forecast项：")
            print(f"  日期: {forecast.get('date')}")
            print(f"  weather_from: {forecast.get('weather_from')}")
            print(f"  weather_to: {forecast.get('weather_to')}")
            
            # 检查hourly数组
            if 'hourly' in forecast:
                print(f"  hourly数组长度: {len(forecast['hourly'])}")
                
                # 打印前3个hourly项
                for j, hourly in enumerate(forecast['hourly'][:3]):
                    print(f"  第{j+1}个hourly项：")
                    for key, value in hourly.items():
                        print(f"    {key}: {value}")
else:
    print(f'API请求失败，状态码: {response.status_code}')
    print(f'API响应内容: {response.text}')
