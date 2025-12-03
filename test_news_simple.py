import requests
import json

# 创建一个简化的测试脚本，用于验证新闻API的核心功能
def test_news_api():
    print("新闻API核心功能测试")
    print("=" * 50)
    
    try:
        api_url = "https://api.yujn.cn/api/new.php"
        response = requests.get(api_url, timeout=10)
        
        print(f"API响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            # 检查API响应结构
            print(f"API返回结构: {list(data.keys())}")
            print(f"状态码: {data.get('code')}")
            print(f"新闻数量: {data.get('count')}")
            
            if data.get('code') == 200:
                news_list = data.get('data', [])
                print(f"新闻列表类型: {type(news_list)}")
                print(f"新闻列表长度: {len(news_list)}")
                
                if isinstance(news_list, list) and news_list:
                    print(f"\n✅ 新闻数据获取成功")
                    
                    # 打印第一条新闻的关键信息
                    first_news = news_list[0]
                    print(f"\n第一条新闻关键信息:")
                    print(f"标题: {first_news.get('title', '无')}")
                    print(f"有图片: {bool(first_news.get('image'))}")
                    print(f"有链接: {bool(first_news.get('url'))}")
                    print(f"有时间: {bool(first_news.get('time'))}")
                    print(f"有摘要: {bool(first_news.get('brief'))}")
                    
                    print("\n✅ 新闻功能已准备就绪")
                else:
                    print("\n❌ 新闻列表为空或格式不正确")
            else:
                print(f"\n❌ API返回错误: {data.get('msg')}")
        else:
            print(f"\n❌ HTTP请求失败")
            
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("=" * 50)

if __name__ == '__main__':
    test_news_api()