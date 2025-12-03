import requests
import json
import time

# 创建一个简单的测试脚本，用于验证新闻功能
def test_news_function():
    # 注意：这里只是一个简化的测试，实际测试需要使用正确的Socket.IO连接方式
    print("新闻功能测试")
    print("=" * 50)
    
    # 首先直接测试新闻API
    try:
        api_url = "https://api.yujn.cn/api/new.php"
        response = requests.get(api_url, timeout=10)
        
        print(f"新闻API响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"API返回: {json.dumps(data, ensure_ascii=False, indent=2)}")
            
            if 'code' in data and data['code'] == 200:
                news_list = data.get('data', [])
                if isinstance(news_list, list) and news_list:
                    print(f"\n获取到{len(news_list)}条新闻")
                    print(f"第一条新闻标题: {news_list[0].get('title')}")
                    print(f"第一条新闻摘要: {news_list[0].get('brief')}")
                    print(f"第一条新闻图片: {news_list[0].get('image')}")
                    print(f"第一条新闻链接: {news_list[0].get('url')}")
                    print(f"第一条新闻时间: {news_list[0].get('time')}")
                    print("\n✅ 新闻API正常工作")
                else:
                    print("\n❌ 未获取到新闻数据")
            else:
                print(f"\n❌ API调用失败: {data.get('msg')}")
        else:
            print(f"\n❌ HTTP请求失败")
            
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {str(e)}")
    
    print("=" * 50)
    print("测试完成！")

if __name__ == '__main__':
    test_news_function()