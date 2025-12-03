# 天气功能演示脚本
# 用于展示天气功能的完整实现，包括模拟数据

import json
from config.config import WEATHER_CONFIG

# 模拟天气数据（用于演示）
mock_weather_data = {
    "code": 200,
    "msg": "success",
    "data": {
        "city": "北京",
        "date": "2023-12-03",
        "time": "17:30",
        "weather": "晴",
        "temperature": "8℃",
        "wind": "北风3级",
        "humidity": "40%",
        "air_quality": "良",
        "pm25": "50",
        "pm10": "80"
    },
    "request_id": "demo-request-id"
}

# 模拟天气消息格式（与实际系统使用的格式一致）
mock_weather_msg = {
    'type': 'weather',
    'username': '@天气',
    'timestamp': '17:30',
    'weather_info': mock_weather_data['data']
}

print("天气功能演示：")
print("=" * 50)
print(f"配置的天气API URL: {WEATHER_CONFIG['api_url']}")
print(f"配置的API Key: {'已配置' if WEATHER_CONFIG['api_key'] else '未配置'}")
print("=" * 50)

print("\n1. 模拟天气API响应数据：")
print(json.dumps(mock_weather_data, ensure_ascii=False, indent=2))

print("\n2. 模拟天气消息格式：")
print(json.dumps(mock_weather_msg, ensure_ascii=False, indent=2))

print("\n3. 前端渲染效果预览：")
print(f"  城市：{mock_weather_data['data']['city']}")
print(f"  日期：{mock_weather_data['data']['date']}")
print(f"  时间：{mock_weather_data['data']['time']}")
print(f"  天气：{mock_weather_data['data']['weather']} {mock_weather_data['data']['temperature']}")
print(f"  风力：{mock_weather_data['data']['wind']}")
print(f"  湿度：{mock_weather_data['data']['humidity']}")
print(f"  空气质量：{mock_weather_data['data']['air_quality']}")
print(f"  PM2.5：{mock_weather_data['data']['pm25']}")
print(f"  PM10：{mock_weather_data['data']['pm10']}")

print("\n" + "=" * 50)
print("注意事项：")
print("1. 当前API返回错误：该接口需绑定手机号后才可使用")
print("2. 请在API提供商处完成手机号绑定后再使用")
print("3. 或者可以更换为其他不需要绑定手机号的天气API")
print("4. 功能代码已完整实现，只需API可用即可正常工作")
