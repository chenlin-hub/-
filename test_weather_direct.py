import requests
import json

# 直接调用天气API并打印完整响应
def test_weather_api_direct():
    api_url = 'https://v2.xxapi.cn/api/weatherDetails'
    api_key = '2a4208e486a3cd6b'
    city = '北京'
    
    params = {
        'city': city,
        'key': api_key
    }
    
    headers = {
        'User-Agent': 'xiaoxiaoapi/1.0.0'
    }
    
    print(f"调用天气API: {api_url}?city={city}&key={api_key}")
    response = requests.get(api_url, params=params, headers=headers, timeout=10)
    
    print(f"响应状态码: {response.status_code}")
    print(f"响应内容:")
    
    try:
        data = response.json()
        print(json.dumps(data, ensure_ascii=False, indent=2))
        
        # 检查数据结构
        print("\n=== 数据结构分析 ===")
        print(f"顶层键: {list(data.keys())}")
        
        if 'data' in data:
            data_section = data['data']
            print(f"data键类型: {type(data_section)}")
            print(f"data键内容: {data_section}")
            
            if isinstance(data_section, dict):
                print(f"data字典键: {list(data_section.keys())}")
                
                # 检查是否有嵌套的data
                if 'data' in data_section:
                    nested_data = data_section['data']
                    print(f"嵌套data类型: {type(nested_data)}")
                    print(f"嵌套data内容: {nested_data}")
                    
                    if isinstance(nested_data, list):
                        print(f"嵌套data列表长度: {len(nested_data)}")
                        if nested_data:
                            print(f"列表第一个元素: {nested_data[0]}")
                            print(f"列表第一个元素键: {list(nested_data[0].keys())}")
    
    except json.JSONDecodeError:
        print("无法解析JSON响应，以下是原始文本:")
        print(response.text)

if __name__ == '__main__':
    test_weather_api_direct()