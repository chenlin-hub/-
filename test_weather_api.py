import requests
import json

# 测试天气API
url = 'https://v2.xxapi.cn/api/weatherDetails'
city = '北京'

# 调用天气API
response = requests.get(url, params={'city': city}, timeout=10)

print(f'API请求URL: {response.url}')
print(f'API响应状态码: {response.status_code}')
print(f'API响应内容: {response.text}')

# 解析响应
if response.status_code == 200:
    data = response.json()
    print(f'API响应数据: {json.dumps(data, ensure_ascii=False, indent=2)}')
