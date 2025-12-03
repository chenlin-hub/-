import requests
import json
import datetime
from config.config import WEATHER_CONFIG

# 测试修复后的天气数据解析v2
print("修复后天气数据解析测试v2")
print("=" * 50)

# 调用天气API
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
    
    if data['code'] == 200:
        # 解析天气数据（与后端代码相同的逻辑）
        weather_data = data.get('data', {})
        forecast_data = {}  # 默认值
        hourly_data = {}  # 默认值
        
        # 从forecast数组中获取最新的天气信息
        if 'forecast' in weather_data and len(weather_data['forecast']) > 0:
            forecast_data = weather_data['forecast'][0]
            
            # 从hourly数组中获取当前小时的天气信息
            if 'hourly' in forecast_data and len(forecast_data['hourly']) > 0:
                hourly_data = forecast_data['hourly'][0]
        
        # 转换为前端需要的格式
        formatted_weather = {
            'city': weather_data.get('city', '未知城市'),
            'date': forecast_data.get('date', datetime.datetime.now().strftime('%Y-%m-%d')),
            'weather': hourly_data.get('weather', forecast_data.get('weather_from', '未知天气')),
            'temperature': hourly_data.get('temperature', '--'),
            'humidity': hourly_data.get('humidity', '--').replace('%', ''),  # 移除百分号
            'wind_direction': hourly_data.get('wind_dir', '--'),
            'wind_power': forecast_data.get('wind_level_from', '--'),
            'pressure': hourly_data.get('pressure', '--').replace('hPa', '').strip()  # 移除hPa
        }
        
        # 打印解析后的数据
        print("解析后的数据：")
        for key, value in formatted_weather.items():
            print(f'{key}: {value}')
            
        # 测试天气图标映射
        print("\n天气图标映射：")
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
        
        weather = formatted_weather.get('weather', '')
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