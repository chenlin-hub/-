import requests
import json
from config.config import WEATHER_CONFIG
import datetime

# 测试修复后的天气数据解析逻辑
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
    
    print("测试最终修复的天气数据解析逻辑：")
    print("=" * 50)
    
    # 模拟修复后的代码逻辑
    if data.get('code') == 200:
        # 获取最新的天气信息 - 数据结构为 data['data']['data'] 列表
        weather_data = data.get('data', {})
        nested_data = weather_data.get('data', [])  # 新的数据路径 data['data']['data']
        
        latest_forecast = {}  # 默认值
        real_time_data = {}  # 默认值
        
        # 获取最新的天气预报信息
        if nested_data:
            latest_forecast = nested_data[0]  # 获取第一个列表项（最新的预报）
            
            # 获取实时天气数据
            real_time_data = latest_forecast.get('real_time_weather', [])[0] if latest_forecast.get('real_time_weather') else {}
        
        # 转换为前端需要的格式
        formatted_weather = {
            'city': weather_data.get('city', '未知城市'),
            'date': latest_forecast.get('date', datetime.datetime.now().strftime('%Y-%m-%d')) if nested_data else datetime.datetime.now().strftime('%Y-%m-%d'),
            'weather': real_time_data.get('weather', '--'),
            'temperature': real_time_data.get('temperature', '--'),
            'humidity': real_time_data.get('humidity', '--').replace('%', ''),  # 移除百分号
            'wind_direction': real_time_data.get('wind_dir', '--'),
            'wind_power': latest_forecast.get('wind_level_from', '--') if nested_data else '--',
            'pressure': real_time_data.get('pressure', '--').replace('hPa', '').strip()  # 移除hPa
        }
        
        # 打印测试结果
        print("解析后的数据：")
        print(f"city: {formatted_weather['city']}")
        print(f"date: {formatted_weather['date']}")
        print(f"weather: {formatted_weather['weather']}")
        print(f"temperature: {formatted_weather['temperature']}")
        print(f"humidity: {formatted_weather['humidity']}")
        print(f"wind_direction: {formatted_weather['wind_direction']}")
        print(f"wind_power: {formatted_weather['wind_power']}")
        print(f"pressure: {formatted_weather['pressure']}")
        
        # 测试天气图标映射
        def get_weather_icon(weather):
            weather_map = {
                "晴": "☀️",
                "多云": "⛅",
                "阴": "☁️",
                "雨": "🌧️",
                "雪": "❄️",
                "雾": "🌫️",
                "霾": "🌫️",
                "雷": "⚡",
                "阵雨": "🌦️",
                "小雨": "🌧️",
                "中雨": "🌧️",
                "大雨": "⛈️"
            }
            for key in weather_map:
                if key in weather:
                    return weather_map[key]
            return "🌤️"
        
        print(f"\n天气图标映射：")
        print(f"天气: {formatted_weather['weather']} -> 图标: {get_weather_icon(formatted_weather['weather'])}")

print("\n测试完成！")
