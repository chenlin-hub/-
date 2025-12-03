import requests

# 配置天气API
WEATHER_CONFIG = {
    'api_url': 'https://v2.xxapi.cn/api/weatherDetails',
    'api_key': '2a4208e486a3cd6b'
}

def test_weather_api():
    # 测试城市
    city = "北京"
    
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
    
    print(f"\n响应状态码: {response.status_code}")
    print(f"\n响应内容:")
    print(response.text)

if __name__ == '__main__':
    test_weather_api()