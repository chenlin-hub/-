import requests
import json
from config.config import WEATHER_CONFIG

# 模拟完整的天气功能测试
print("完整天气功能测试")
print("=" * 50)

# 测试1：API调用
print("\n1. 测试天气API调用：")
url = WEATHER_CONFIG['api_url']
city = '北京'

params = {'city': city}
if WEATHER_CONFIG.get('api_key'):
    params['key'] = WEATHER_CONFIG['api_key']
    params['appid'] = WEATHER_CONFIG['api_key']
    params['token'] = WEATHER_CONFIG['api_key']

response = requests.get(url, params=params, timeout=10)
print(f'API请求URL: {response.url}')
print(f'API响应状态码: {response.status_code}')

if response.status_code == 200:
    data = response.json()
    print(f'API响应数据: {json.dumps(data, ensure_ascii=False, indent=2)}')
    
    # 测试2：数据解析
    print("\n2. 测试数据解析：")
    if data['code'] == 200:
        weather_data = data['data']
        
        # 检查前端需要的字段是否存在
        required_fields = ['city', 'date', 'weather', 'temperature', 'humidity', 'wind_direction', 'wind_power', 'pressure']
        for field in required_fields:
            if field in weather_data:
                print(f'✓ {field}: {weather_data[field]}')
            else:
                print(f'✗ {field}: 不存在')
        
        # 测试3：天气图标映射
        print("\n3. 测试天气图标映射：")
        weather_icon_map = {
            '晴': '☀️',
            '多云': '⛅',
            '阴': '☁️',
            '小雨': '🌧️',
            '中雨': '🌧️',
            '大雨': '⛈️',
            '暴雨': '⛈️',
            '雷阵雨': '⛈️',
            '雪': '❄️',
            '雾': '🌫️',
            '霾': '🌫️'
        }
        
        weather = weather_data.get('weather', '')
        icon = '🌤️'  # 默认图标
        for key, value in weather_icon_map.items():
            if key in weather:
                icon = value
                break
        
        print(f'天气: {weather} -> 图标: {icon}')
    else:
        print(f'API调用失败: {data.get("msg", "未知错误")}')
else:
    print(f'API请求失败，状态码: {response.status_code}')

print("\n测试完成！")