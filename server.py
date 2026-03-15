import http.server
import socketserver
import json
import subprocess
import os
from datetime import datetime

PORT = 8000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # 添加CORS头
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        # 处理预检请求
        self.send_response(200)
        self.end_headers()
    
    def do_GET(self):
        # 处理静态文件请求
        if self.path.startswith('/frontend/'):
            # 尝试提供静态文件
            try:
                super().do_GET()
            except Exception as e:
                print(f"处理静态文件请求失败: {str(e)}")
                self.send_error(404)
        else:
            # 对于其他GET请求，返回404
            self.send_error(404)
    
    def do_POST(self):
        if self.path == '/api/crawl':
            self.handle_crawl()
        elif self.path == '/api/generate':
            self.handle_generate()
        elif self.path == '/api/files':
            self.handle_files()
        elif self.path == '/api/read':
            self.handle_read()
        elif self.path == '/api/save':
            self.handle_save()
        else:
            self.send_error(404)
    
    def handle_crawl(self):
        # 调用main.py抓取热点信息
        try:
            result = subprocess.run(['python', 'main.py'], capture_output=True, text=True, cwd=os.getcwd())
            if result.returncode == 0:
                # 找到最新生成的热点文件
                today = datetime.now().strftime('%Y-%m-%d')
                news_dir = os.path.join('news_data', today)
                if os.path.exists(news_dir):
                    files = [f for f in os.listdir(news_dir) if f.startswith('hot_news_')]
                    if files:
                        files.sort(reverse=True)
                        latest_file = os.path.join(news_dir, files[0])
                        with open(latest_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.end_headers()
                        self.wfile.write(json.dumps({'success': True, 'file': latest_file, 'content': content}).encode('utf-8'))
                        return
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': True, 'message': '抓取成功'}).encode('utf-8'))
            else:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': False, 'error': result.stderr}).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': str(e)}).encode('utf-8'))
    
    def handle_generate(self):
        try:
            # 读取请求体
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length > 0:
                post_data = self.rfile.read(content_length).decode('utf-8')
                data = json.loads(post_data)
                hotspot_content = data.get('hotspot_content')
            else:
                hotspot_content = None
            
            if not hotspot_content:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': False, 'error': '请先抓取或选择热点信息'}).encode('utf-8'))
                return
            
            # 临时保存热点内容到文件
            today = datetime.now().strftime('%Y-%m-%d')
            temp_dir = os.path.join('news_data', today)
            os.makedirs(temp_dir, exist_ok=True)
            timestamp = datetime.now().strftime('%H-%M-%S')
            temp_file = os.path.join(temp_dir, f'hot_news_{timestamp}.txt')
            
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(hotspot_content)
            
            # 调用main_story.py生成网文
            print(f"开始生成网文，临时热点文件: {temp_file}")
            result = subprocess.run(['python', 'main_story.py', '--material', temp_file], capture_output=True, text=True, cwd=os.getcwd(), timeout=300)  # 增加超时时间到5分钟
            print(f"生成网文命令执行完成，返回码: {result.returncode}")
            print(f"标准输出: {result.stdout}")
            print(f"标准错误: {result.stderr}")
            
            if result.returncode == 0:
                # 找到最新生成的网文文件
                today = datetime.now().strftime('%Y-%m-%d')
                story_dir = os.path.join('story_data', today)
                print(f"检查故事目录: {story_dir}")
                if os.path.exists(story_dir):
                    files = [f for f in os.listdir(story_dir) if f.startswith('story_')]
                    print(f"找到故事文件: {files}")
                    if files:
                        files.sort(reverse=True)
                        latest_file = os.path.join(story_dir, files[0])
                        print(f"最新故事文件: {latest_file}")
                        with open(latest_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.end_headers()
                        self.wfile.write(json.dumps({'success': True, 'file': latest_file, 'content': content}).encode('utf-8'))
                        return
                # 如果没有找到文件，返回一个默认的成功消息和空内容
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': True, 'message': '生成成功', 'content': '网文生成成功，但未找到生成的文件'}).encode('utf-8'))
            else:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': False, 'error': result.stderr}).encode('utf-8'))
        except subprocess.TimeoutExpired:
            error_msg = "生成网文超时，请检查网络连接和API响应时间"
            print(f"生成网文异常: {error_msg}")
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': error_msg}).encode('utf-8'))
        except Exception as e:
            print(f"生成网文异常: {str(e)}")
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': str(e)}).encode('utf-8'))
    
    def handle_files(self):
        # 获取文件列表
        try:
            hotspot_files = []
            material_files = []
            
            # 遍历news_data目录
            if os.path.exists('news_data'):
                for root, dirs, files in os.walk('news_data'):
                    for file in files:
                        if file.startswith('hot_news_'):
                            file_path = os.path.join(root, file)
                            relative_path = os.path.relpath(file_path, os.getcwd())
                            # 提取日期和时间
                            date = os.path.basename(root)
                            time = file.replace('hot_news_', '').replace('.txt', '')
                            hotspot_files.append({'value': relative_path, 'text': f'{date} {time}'})
                            material_files.append({'value': relative_path, 'text': f'{date} {time}'})
            
            # 添加source_material.txt
            if os.path.exists('source_material.txt'):
                material_files.append({'value': 'source_material.txt', 'text': '自定义素材'})
            
            # 按日期和时间排序
            hotspot_files.sort(key=lambda x: x['value'], reverse=True)
            material_files.sort(key=lambda x: x['value'], reverse=True)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'hotspot_files': hotspot_files, 'material_files': material_files}).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': str(e)}).encode('utf-8'))
    
    def handle_read(self):
        # 读取文件内容
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        data = json.loads(post_data)
        file_path = data.get('file_path')
        
        if not file_path:
            self.send_response(400)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': '请指定文件路径'}).encode('utf-8'))
            return
        
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': True, 'content': content}).encode('utf-8'))
            else:
                self.send_response(404)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': False, 'error': '文件不存在'}).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': str(e)}).encode('utf-8'))
    
    def handle_save(self):
        # 保存文件内容
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        data = json.loads(post_data)
        file_path = data.get('file_path')
        content = data.get('content')
        
        if not file_path or not content:
            self.send_response(400)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': '请指定文件路径和内容'}).encode('utf-8'))
            return
        
        try:
            # 确保目录存在
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': True, 'message': '保存成功'}).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': False, 'error': str(e)}).encode('utf-8'))

if __name__ == '__main__':
    # 创建服务器实例
    httpd = socketserver.TCPServer(('', PORT), MyHTTPRequestHandler)
    print(f'Server running at http://localhost:{PORT}')
    # 持续运行服务器
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('Server stopped by user')
        httpd.shutdown()
        httpd.server_close()
