import requests
import json
from config.config import WEATHER_CONFIG

# 调试天气API返回的数据结构v2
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
    
    print("调试信息v2：")
    print("=" * 50)
    
    # 检查完整的data结构
    print(f"顶层键: {list(data.keys())}")
    print(f"code: {data.get('code')}")
    
    if 'data' in data:
        print(f"\ndata中的键: {list(data['data'].keys())}")
        
        # 检查是否有嵌套的data键
        if 'data' in data['data']:
            print(f"\ndata['data']中的键: {list(data['data']['data'].keys())}")
            
            # 检查嵌套的data中的forecast数组
            if 'forecast' in data['data']['data']:
                print(f"\nforecast数组长度: {len(data['data']['data']['forecast'])}")
                
                for i, forecast in enumerate(data['data']['data']['forecast']):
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

# 打印完整的响应（如果需要）
# print(f"完整响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
