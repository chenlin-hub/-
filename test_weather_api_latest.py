import requests
import json
import datetime

# 配置天气API
WEATHER_CONFIG = {
    'api_url': 'https://v2.xxapi.cn/api/weatherDetails',
    'api_key': '2a4208e486a3cd6b'
}

def test_weather_api(city):
    # 使用配置文件中的天气API
    api_url = WEATHER_CONFIG['api_url']
    params = {
        'city': city,
        'key': WEATHER_CONFIG['api_key']
    }
    
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0'
    }
    
    print(f"调用天气API: {api_url}?city={city}&key={WEATHER_CONFIG['api_key']}")
    response = requests.get(api_url, params=params, headers=headers, timeout=10)
    
    print(f"响应状态码: {response.status_code}")
    print("\n完整响应内容:")
    print(response.text)
    
    if response.status_code == 200:
        # 解析API响应
        data = response.json()
        
        # 检查API响应是否成功
        if 'code' in data and data['code'] == 200:
            print("\nAPI调用成功！")
            print("\n数据结构分析:")
            print(f"顶级键: {list(data.keys())}")
            
            # 解析天气数据 - 正确的数据结构
            weather_data = data.get('data', {})
            print(f"\ndata键内容: {type(weather_data)}")
            print(f"weather_data键: {list(weather_data.keys())}")
            
            # 检查是否有小时预报
            if 'hourly_forecast' in weather_data:
                print(f"\nhourly_forecast长度: {len(weather_data['hourly_forecast'])}")
                if weather_data['hourly_forecast']:
                    print(f"hourly_forecast[0]键: {list(weather_data['hourly_forecast'][0].keys())}")
                    print(f"hourly_forecast[0]内容: {json.dumps(weather_data['hourly_forecast'][0], ensure_ascii=False, indent=2)}")
            
            # 转换为前端需要的格式
            real_time_data = weather_data['hourly_forecast'][0] if 'hourly_forecast' in weather_data and weather_data['hourly_forecast'] else {}
            
            formatted_weather = {
                'city': weather_data.get('city', '未知城市'),
                'date': weather_data.get('date', datetime.datetime.now().strftime('%Y-%m-%d')),
                'weather': real_time_data.get('weather', '--'),
                'description': real_time_data.get('description', real_time_data.get('weather', '')),
                'temperature': real_time_data.get('temperature', '--'),
                'humidity': real_time_data.get('humidity', '--').replace('%', ''),  # 移除百分号
                'wind_direction': real_time_data.get('wind_dir', '--'),
                'wind_power': weather_data.get('wind_level_from', '--'),
                'pressure': real_time_data.get('pressure', '--').replace('hPa', '').strip()  # 移除hPa
            }
            
            print(f"\n格式化后的天气数据: {json.dumps(formatted_weather, ensure_ascii=False, indent=2)}")
            return formatted_weather
        else:
            print(f"API调用失败，错误码: {data.get('code', '未知')}")
            print(f"错误信息: {data.get('msg', '无')}")
    else:
        print(f"HTTP请求失败，状态码: {response.status_code}")

# 测试天气API
if __name__ == '__main__':
    test_city = "北京"
    print(f"测试城市: {test_city}")
    test_weather_api(test_city)