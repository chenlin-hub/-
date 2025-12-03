import asyncio
import websockets
import json

async def test_movie_command():
    # 连接到WebSocket服务器
    uri = "ws://127.0.0.1:34567/socket.io/?EIO=3&transport=websocket"
    async with websockets.connect(uri) as websocket:
        print("连接成功")
        
        # 发送初始握手消息
        await websocket.send("40")
        response = await websocket.recv()
        print(f"握手响应: {response}")
        
        # 发送登录请求
        login_msg = {
            "type": "login",
            "username": "test_user",
            "room": "test_room"
        }
        await websocket.send(f'42["login",{json.dumps(login_msg)}]')
        response = await websocket.recv()
        print(f"登录响应: {response}")
        
        # 发送@电影命令
        movie_msg = {
            "type": "text",
            "message": "@电影 https://www.example.com/movie.mp4"
        }
        await websocket.send(f'42["message",{json.dumps(movie_msg)}]')
        print("已发送@电影命令")
        
        # 接收响应
        try:
            response = await websocket.recv()
            print(f"命令响应: {response}")
        except websockets.exceptions.ConnectionClosed:
            print("连接已关闭")
        
        await asyncio.sleep(2)
        
        print("测试完成")

if __name__ == "__main__":
    asyncio.run(test_movie_command())