import subprocess
import os
import time

if __name__ == '__main__':
    print("正在启动热点网文管理系统...")
    
    # 启动HTTP服务器
    server_process = subprocess.Popen(['python', 'server.py'], cwd=os.getcwd())
    
    # 等待服务器启动
    time.sleep(2)
    
    print("服务器已启动，运行在 http://localhost:8000")
    print("前端管理页面地址: http://localhost:8000/frontend/index.html")
    print("按 Ctrl+C 停止服务器")
    
    try:
        # 保持主进程运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("正在停止服务器...")
        server_process.terminate()
        server_process.wait()
        print("服务器已停止")
