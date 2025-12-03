import sys
import os
import json
from openai import OpenAI

# 导入配置
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config.config import OPENAI_CONFIG

def test_api_call():
    try:
        print(f"\n=== 测试API配置信息 ===")
        print(f"API密钥: {OPENAI_CONFIG['api_key']}")
        print(f"API基础URL: {OPENAI_CONFIG.get('base_url')}")
        print(f"模型: {OPENAI_CONFIG['model']}")
        
        # 创建OpenAI客户端
        client = OpenAI(
            api_key=OPENAI_CONFIG['api_key'],
            base_url=OPENAI_CONFIG.get('base_url')
        )
        
        # 测试不同的问题
        test_questions = [
            "你好，介绍一下你自己",
            "今天天气怎么样？",
            "什么是人工智能？",
            "推荐一本好书",
            "如何学习Python编程？"
        ]
        
        system_prompt = "你是一个名为'成小理'的AI助手，能够与用户进行自然、流畅的对话，解答各种问题，提供帮助和信息。你可以讨论任何话题，包括但不限于学习、生活、科技、文化等方面，回答要友好、准确、有帮助。"
        
        for i, question in enumerate(test_questions):
            print(f"\n=== 测试问题 {i+1}: {question} ===")
            
            try:
                # 调用API
                completion = client.chat.completions.create(
                    model=OPENAI_CONFIG['model'],
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": question}
                    ],
                    temperature=OPENAI_CONFIG['temperature'],
                    max_tokens=OPENAI_CONFIG['max_tokens'],
                    stream=False  # 禁用流式响应，便于调试
                )
                
                # 输出响应
                if completion.choices and completion.choices[0].message:
                    response = completion.choices[0].message.content
                    print(f"✓ 响应成功:")
                    print(f"  {response}")
                else:
                    print(f"✗ 响应格式错误: {completion}")
                    
            except Exception as e:
                print(f"✗ API调用失败: {e}")
                import traceback
                traceback.print_exc()
                
    except Exception as e:
        print(f"✗ 脚本执行失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_api_call()
