import requests

def test_news_api():
    api_url = "https://api.yujn.cn/api/new.php"
    
    try:
        response = requests.get(api_url, timeout=10)
        print(f"API响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"API返回数据: {data}")
            print(f"数据类型: {type(data)}")
            
            # 如果是列表，打印第一个元素
            if isinstance(data, list) and data:
                print(f"第一个新闻项: {data[0]}")
                print(f"新闻项键: {list(data[0].keys())}")
            elif isinstance(data, dict):
                print(f"API返回字典结构，键: {list(data.keys())}")
        else:
            print(f"API请求失败，响应内容: {response.text}")
            
    except Exception as e:
        print(f"测试新闻API时发生错误: {str(e)}")

if __name__ == '__main__':
    test_news_api()