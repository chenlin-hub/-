import requests
import json
from config.config import WEATHER_CONFIG

# 测试天气API
url = WEATHER_CONFIG['api_url']
city = '北京'

# 构建参数
params = {'city': city}

# 添加API Key（如果有）
if WEATHER_CONFIG.get('api_key'):
    params['key'] = WEATHER_CONFIG['api_key']
    # 也尝试添加常见的其他认证参数
    params['appid'] = WEATHER_CONFIG['api_key']
    params['token'] = WEATHER_CONFIG['api_key']

# 调用天气API
response = requests.get(url, params=params, timeout=10)

print(f'API请求URL: {response.url}')
print(f'API响应状态码: {response.status_code}')
print(f'API响应内容: {response.text}')

# 解析响应
if response.status_code == 200:
    data = response.json()
    print(f'API响应数据: {json.dumps(data, ensure_ascii=False, indent=2)}')
