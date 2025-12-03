#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试@电影功能的后端处理逻辑
"""

import re
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_movie_command():
    """测试@电影命令处理逻辑"""
    print("=== 测试@电影命令处理逻辑 ===")
    
    # 模拟用户输入的消息
    test_messages = [
        "@电影 https://www.example.com/movie.mp4",
        "@电影 http://example.com/video.avi",
        "@电影 invalid-url",
        "@电影 ",
        "@电影"
    ]
    
    # 模拟@电影命令处理逻辑
    for message in test_messages:
        print(f"\n测试输入: {message}")
        try:
            if message.startswith('@电影'):
                parts = message.split(' ', 1)
                if len(parts) > 1:
                    url = parts[1].strip()
                    if url.startswith('http://') or url.startswith('https://'):
                        # 生成解析后的iframe URL
                        jx_server = 'https://jx.m3u8.tv/jiexi/?url='
                        iframe_url = f'{jx_server}{url}'
                        print(f"✓ URL格式正确: {url}")
                        print(f"✓ 生成的解析URL: {iframe_url}")
                        print("✓ 应该发送movie类型消息")
                    else:
                        print("✗ URL格式不正确，请提供以http://或https://开头的链接")
                else:
                    print("✗ 缺少URL，请提供电影URL，格式：@电影 [url]")
        except Exception as e:
            print(f"✗ 处理失败：{str(e)}")

if __name__ == "__main__":
    test_movie_command()