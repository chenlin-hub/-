#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单测试@成小理AI对话功能的改进
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 模拟处理AI对话的核心逻辑
from main import AI_ASSISTANT_NAME_LI


def test_ai_response():
    print("@成小理AI对话功能改进测试")
    print("=" * 50)
    
    # 测试用例
    test_messages = [
        "@成小理 你好",
        "@成小理 今天天气怎么样？",
        "@成小理 什么是人工智能？",
        "@成小理 推荐一本好书",
        "@成小理 如何学习Python编程？",
        "@成小理 成都理工大学的历史",
    ]
    
    for message in test_messages:
        print(f"\n用户消息: {message}")
        
        # 移除@小成或@成小理前缀
        content = message.replace(AI_ASSISTANT_NAME_LI, '', 1).strip()
        print(f"实际问题: {content}")
        
        # 根据问题内容生成不同的模拟响应
        content_lower = content.lower()
        
        # 问候类问题
        if any(greet in content_lower for greet in ['你好', 'hello', 'hi', '嗨']):
            mock_response = "你好！我是成小理，很高兴能和你聊天。有什么问题或话题你想和我讨论吗？我会尽力提供有用的信息和帮助。"
        # 天气类问题
        elif any(weather in content_lower for weather in ['天气', '温度', '下雨', '晴天']):
            mock_response = "关于天气情况，我建议你查看当地的天气预报应用或网站，它们能提供最准确的实时天气信息。如果你想了解如何查看天气预报，我可以为你提供一些建议。"
        # AI类问题
        elif any(ai in content_lower for ai in ['人工智能', 'ai', '机器学习', '深度学习']):
            mock_response = "人工智能（AI）是计算机科学的一个分支，致力于让机器模拟人类的智能行为。它包括机器学习、深度学习等技术，应用于语音识别、图像分类、自动驾驶等领域。AI正在改变我们的生活方式和工作方式。"
        # 书籍推荐类问题
        elif any(book in content_lower for book in ['书', '推荐', '阅读', '好书']):
            mock_response = "我推荐你阅读《百年孤独》（加西亚·马尔克斯），这是一部魔幻现实主义的经典之作。如果你喜欢科技类书籍，可以看看《未来简史》（尤瓦尔·赫拉利）。当然，选择书籍还要根据你的兴趣爱好来决定。"
        # 编程类问题
        elif any(code in content_lower for code in ['编程', 'python', 'java', 'c++', '学习编程']):
            mock_response = "学习编程可以从Python开始，它语法简洁易懂，适合初学者。你可以通过在线教程、视频课程和实践项目来学习。推荐的学习资源包括：Python官方文档、Codecademy、Coursera等平台的编程课程。"
        # 成都理工大学相关问题
        elif any(cdut in content_lower for cdut in ['成都理工大学', '成理', '学校', '历史']):
            mock_response = "成都理工大学是一所位于中国四川省成都市的综合性大学，成立于1956年。学校以地质、能源、资源科学、核技术、环境科学等为优势学科，是中国地球科学领域的重要研究机构之一。学校现有多个校区，在校学生超过3万人。"
        # 其他问题
        else:
            mock_response = "这是一个有趣的问题！由于我当前的API连接有限，我无法为你提供详细的回答。不过，我可以给你一些基本的思路：你可以尝试搜索相关资料，或者咨询专业人士。如果你有其他问题，我很乐意继续为你提供帮助。"
        
        print(f"AI响应: {mock_response}")
        print("-" * 50)

if __name__ == "__main__":
    test_ai_response()