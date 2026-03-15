import os
import json
import requests
from datetime import datetime

class StoryGenerator:
    def __init__(self, config_file='config_story.json', material_file=None):
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        self.storage_dir = self.config['storage_dir']
        self.input_dir = self.config['input_dir']
        self.model_config = self.config['model']
        self.story_config = self.config['story']
        self.prompt_template = self.config['prompt']['template']
        self.material_file = material_file  # 用户指定的素材文件路径
    
    def create_directory(self):
        today = datetime.now().strftime('%Y-%m-%d')
        dir_path = os.path.join(self.storage_dir, today)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
        return dir_path
    
    def read_latest_events(self):
        # 读取用户指定的素材文件
        if self.material_file:
            if not os.path.exists(self.material_file):
                print(f"未找到素材文件: {self.material_file}")
                raise FileNotFoundError(f"素材文件不存在: {self.material_file}")
            
            # 读取文件内容
            with open(self.material_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"读取素材文件: {self.material_file}")
            return content
        else:
            # 获取最新的热点事件文件
            today = datetime.now().strftime('%Y-%m-%d')
            input_dir = os.path.join(self.input_dir, today)
            
            if not os.path.exists(input_dir):
                print(f"未找到今日热点事件目录: {input_dir}")
                raise FileNotFoundError(f"今日热点事件目录不存在: {input_dir}")
            
            # 获取目录下所有文件，按修改时间排序
            files = [os.path.join(input_dir, f) for f in os.listdir(input_dir) if f.endswith('.txt')]
            if not files:
                print(f"未找到今日热点事件文件: {input_dir}")
                raise FileNotFoundError(f"今日热点事件文件不存在: {input_dir}")
            
            # 按修改时间排序，获取最新的文件
            files.sort(key=os.path.getmtime, reverse=True)
            latest_file = files[0]
            
            # 读取文件内容
            with open(latest_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"读取热点事件文件: {latest_file}")
            return content
    
    def generate_story(self, events):
        # 构建prompt
        prompt = self.prompt_template.format(
            style=self.story_config['style'],
            word_count=self.story_config['word_count'],
            title=self.story_config['title'],
            chapter=self.story_config['chapter'],
            events=events
        )
        
        # 调用大模型
        if self.model_config['type'] == 'openai':
            story = self.call_openai(prompt)
            if not story or "由于调用大模型时出现错误" in story:
                # 如果调用真实大模型失败，直接报错
                print("调用OpenAI失败，无法生成故事")
                raise Exception("调用OpenAI失败，无法生成故事")
            return story
        elif self.model_config['type'] == 'kimi':
            story = self.call_kimi(prompt)
            if not story or "由于调用Kimi时出现错误" in story:
                # 如果调用真实大模型失败，直接报错
                print("调用Kimi失败，无法生成故事")
                raise Exception("调用Kimi失败，无法生成故事")
            return story
        elif self.model_config['type'] == 'doubao':
            story = self.call_doubao(prompt, events)
            if not story:
                # 如果调用真实大模型失败，直接报错
                print("调用豆包失败，无法生成故事")
                raise Exception("调用豆包失败，无法生成故事")
            return story
        else:
            print(f"不支持的模型类型: {self.model_config['type']}")
            raise Exception(f"不支持的模型类型: {self.model_config['type']}")
    
    def call_openai(self, prompt):
        try:
            # 检查API密钥是否配置
            if self.model_config['api_key'] == 'YOUR_API_KEY':
                print("API密钥未配置，请在config_story.json中设置正确的API密钥")
                # 生成一个模拟的故事，以便测试程序流程
                return f"# 《{self.story_config['title']}》第{self.story_config['chapter']}章\n\n这是一个模拟的{self.story_config['style']}风格故事，基于今日的热点事件。\n\n由于API密钥未配置，无法调用真实的大模型生成故事。请在config_story.json中设置正确的API密钥后重新运行。\n\n结尾留有悬念，为下一章做铺垫..."
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f"Bearer {self.model_config['api_key']}"
            }
            data = {
                'model': self.model_config['model_name'],
                'messages': [
                    {'role': 'system', 'content': '你是一位优秀的网络小说作家，擅长将现实热点事件融入到虚构故事中。'},
                    {'role': 'user', 'content': prompt}
                ],
                'max_tokens': self.story_config['word_count'] * 2,  # 预留足够的token
                'temperature': 0.7
            }
            
            print("正在调用大模型生成故事...")
            print(f"API端点: {self.model_config['api_endpoint']}")
            print(f"模型名称: {self.model_config['model_name']}")
            
            # 增加超时时间，添加重试机制
            session = requests.Session()
            adapter = requests.adapters.HTTPAdapter(max_retries=3)
            session.mount('http://', adapter)
            session.mount('https://', adapter)
            
            # 尝试使用代理（如果需要）
            proxies = {
                'http': 'http://127.0.0.1:7890',
                'https': 'http://127.0.0.1:7890'
            }
            
            try:
                # 尝试使用代理
                print("尝试使用代理连接...")
                response = session.post(
                    self.model_config['api_endpoint'], 
                    headers=headers, 
                    json=data, 
                    timeout=60,  # 增加超时时间到60秒
                    proxies=proxies
                )
            except Exception as proxy_error:
                print(f"使用代理连接失败: {proxy_error}")
                print("尝试直接连接...")
                # 尝试直接连接
                response = session.post(
                    self.model_config['api_endpoint'], 
                    headers=headers, 
                    json=data, 
                    timeout=60  # 增加超时时间到60秒
                )
            
            print(f"HTTP状态码: {response.status_code}")
            response.raise_for_status()
            
            result = response.json()
            story = result['choices'][0]['message']['content']
            print("故事生成成功")
            return story
        except requests.exceptions.Timeout as e:
            print(f"调用大模型超时: {e}")
            # 生成一个模拟的故事，以便测试程序流程
            return f"# 《{self.story_config['title']}》第{self.story_config['chapter']}章\n\n这是一个模拟的{self.story_config['style']}风格故事，基于今日的热点事件。\n\n由于调用大模型时出现超时错误，无法生成真实的故事。请检查网络连接后重新运行。\n\n结尾留有悬念，为下一章做铺垫..."
        except requests.exceptions.ConnectionError as e:
            print(f"调用大模型连接错误: {e}")
            # 生成一个模拟的故事，以便测试程序流程
            return f"# 《{self.story_config['title']}》第{self.story_config['chapter']}章\n\n这是一个模拟的{self.story_config['style']}风格故事，基于今日的热点事件。\n\n由于调用大模型时出现连接错误，无法生成真实的故事。请检查网络连接或代理设置后重新运行。\n\n结尾留有悬念，为下一章做铺垫..."
        except Exception as e:
            print(f"调用大模型失败: {e}")
            # 生成一个模拟的故事，以便测试程序流程
            return f"# 《{self.story_config['title']}》第{self.story_config['chapter']}章\n\n这是一个模拟的{self.story_config['style']}风格故事，基于今日的热点事件。\n\n由于调用大模型时出现错误，无法生成真实的故事。错误信息: {str(e)}\n\n结尾留有悬念，为下一章做铺垫..."
    
    def call_kimi(self, prompt):
        try:
            # 检查API密钥是否配置
            kimi_config = self.model_config.get('kimi', {})
            if kimi_config.get('api_key') == 'YOUR_KIMI_API_KEY':
                print("Kimi API密钥未配置，请在config_story.json中设置正确的API密钥")
                # 生成一个模拟的故事，以便测试程序流程
                return f"# 《{self.story_config['title']}》第{self.story_config['chapter']}章\n\n这是一个模拟的{self.story_config['style']}风格故事，基于今日的热点事件。\n\n由于Kimi API密钥未配置，无法调用真实的大模型生成故事。请在config_story.json中设置正确的API密钥后重新运行。\n\n结尾留有悬念，为下一章做铺垫..."
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f"Bearer {kimi_config['api_key']}"
            }
            data = {
                'model': kimi_config['model_name'],
                'messages': [
                    {'role': 'system', 'content': '你是一位优秀的网络小说作家，擅长将现实热点事件融入到虚构故事中。'},
                    {'role': 'user', 'content': prompt}
                ],
                'max_tokens': self.story_config['word_count'] * 2,  # 预留足够的token
                'temperature': 0.7
            }
            
            print("正在调用Kimi生成故事...")
            print(f"API端点: {kimi_config['api_endpoint']}")
            print(f"模型名称: {kimi_config['model_name']}")
            
            # 增加超时时间，添加重试机制
            session = requests.Session()
            adapter = requests.adapters.HTTPAdapter(max_retries=3)
            session.mount('http://', adapter)
            session.mount('https://', adapter)
            
            response = session.post(
                kimi_config['api_endpoint'], 
                headers=headers, 
                json=data, 
                timeout=60  # 增加超时时间到60秒
            )
            
            print(f"HTTP状态码: {response.status_code}")
            response.raise_for_status()
            
            result = response.json()
            story = result['choices'][0]['message']['content']
            print("故事生成成功")
            return story
        except Exception as e:
            print(f"调用Kimi失败: {e}")
            # 生成一个模拟的故事，以便测试程序流程
            return f"# 《{self.story_config['title']}》第{self.story_config['chapter']}章\n\n这是一个模拟的{self.story_config['style']}风格故事，基于今日的热点事件。\n\n由于调用Kimi时出现错误，无法生成真实的故事。错误信息: {str(e)}\n\n结尾留有悬念，为下一章做铺垫..."
    
    def call_doubao(self, prompt, events):
        try:
            # 检查API密钥是否配置
            doubao_config = self.model_config.get('doubao', {})
            if not doubao_config or not doubao_config.get('api_key') or doubao_config.get('api_key') == 'YOUR_DOBAO_API_KEY':
                print("豆包 API密钥未配置，请在config_story.json中设置正确的API密钥")
                # 直接返回错误信息，不生成模拟故事
                raise Exception("豆包 API密钥未配置，请在config_story.json中设置正确的API密钥")
            
            # 不限制prompt长度，使用完整的prompt
            print(f"Prompt长度: {len(prompt)}字符")
            
            # 根据实际文件内容确定max_completion_tokens
            # 估算每个字符大约需要1.3个token，预留20%的余量
            content_length = len(events)
            estimated_tokens = int(content_length * 1.3 * 1.2)
            # 设置一个合理的最大值，避免超过模型限制
            max_completion_tokens = min(estimated_tokens, 65535)
            print(f"根据文件内容估算的token数: {estimated_tokens}")
            print(f"设置的max_completion_tokens: {max_completion_tokens}")
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f"Bearer {doubao_config['api_key']}"
            }
            # 使用豆包API的正确请求体结构（参考测试脚本的成功格式）
            model_name = doubao_config.get('model_name', 'doubao-seed-1-6-lite-251015')
            data = {
                'model': model_name,  # 从配置文件中读取模型名称
                'max_completion_tokens': max_completion_tokens,
                'messages': [
                    {
                        'role': 'system',
                        'content': '你是一位优秀的网络小说作家，擅长将现实热点事件融入到虚构故事中。'
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                'temperature': 0.7
            }
            
            # 从配置文件中读取API端点
            api_endpoint = doubao_config.get('api_endpoint', 'https://ark.cn-beijing.volces.com/api/v3/chat/completions')
            print("正在调用豆包生成故事...")
            print(f"API端点: {api_endpoint}")
            print(f"模型名称: {model_name}")
            print(f"API密钥: {doubao_config['api_key'][:10]}...")  # 只显示API密钥的前10个字符
            print(f"Prompt长度: {len(prompt)}字符")
            print("正在发送请求...")
            
            # 直接使用requests.post，与测试脚本保持一致
            response = requests.post(
                api_endpoint, 
                headers=headers, 
                json=data, 
                timeout=60  # 与测试脚本保持一致
            )
            
            print(f"HTTP状态码: {response.status_code}")
            print(f"响应内容: {response.text}")
            
            response.raise_for_status()
            print("响应状态码正常")
            
            result = response.json()
            print("\n解析响应成功")
            print(f"响应结构: {json.dumps(result, indent=2, ensure_ascii=False)}")
            
            # 提取故事内容（与测试脚本保持一致）
            story = ""
            if 'choices' in result:
                print(f"Choices列表长度: {len(result['choices'])}")
                for i, choice in enumerate(result['choices']):
                    print(f"Choice {i} 类型: {type(choice).__name__}")
                    print(f"Choice {i} 键: {list(choice.keys())}")
                    if 'message' in choice:
                        message = choice['message']
                        print(f"Message 类型: {type(message).__name__}")
                        print(f"Message 键: {list(message.keys())}")
                        print(f"Message role: {message.get('role')}")
                        if message.get('role') == 'assistant' and 'content' in message:
                            story = message['content']
                            print(f"提取到故事内容: {story[:100]}...")
                            break
            
            if not story:
                print("未从豆包API响应中提取到故事内容")
                # 直接报错，不返回模拟内容
                raise Exception("未从豆包API响应中提取到故事内容")
            
            print("故事生成成功")
            print(f"生成的故事: {story[:100]}...")  # 只显示故事的前100个字符
            return story
        except requests.exceptions.Timeout as timeout_e:
            print(f"请求超时: {timeout_e}")
            import traceback
            traceback.print_exc()
            raise Exception(f"请求超时: {timeout_e}")
        except requests.exceptions.ConnectionError as conn_e:
            print(f"连接错误: {conn_e}")
            import traceback
            traceback.print_exc()
            raise Exception(f"连接错误: {conn_e}")
        except requests.exceptions.HTTPError as http_e:
            print(f"HTTP错误: {http_e}")
            print(f"状态码: {http_e.response.status_code if http_e.response else '未知'}")
            print(f"响应内容: {http_e.response.text if http_e.response else '无'}")
            import traceback
            traceback.print_exc()
            raise Exception(f"HTTP错误: {http_e}")
        except Exception as e:
            print(f"调用豆包失败: {e}")
            import traceback
            traceback.print_exc()
            raise Exception(f"调用豆包失败: {e}")
    
    def save_story(self, story):
        dir_path = self.create_directory()
        timestamp = datetime.now().strftime('%H-%M-%S')
        file_name = f"story_{self.story_config['style']}_{timestamp}.txt"
        file_path = os.path.join(dir_path, file_name)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(story)
        
        return file_path
    
    def run(self):
        # 读取热点事件
        events = self.read_latest_events()
        if not events:
            print("未找到热点事件，无法生成网文")
            raise Exception("未找到热点事件，无法生成网文")
        
        # 生成网文
        story = self.generate_story(events)
        if not story:
            print("生成网文失败")
            raise Exception("生成网文失败")
        
        # 保存网文
        file_path = self.save_story(story)
        print(f"网文已保存到: {file_path}")
        return file_path

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='生成基于热点事件的网文')
    parser.add_argument('--material', type=str, help='指定素材文件路径')
    parser.add_argument('--config', type=str, default='config_story.json', help='配置文件路径')
    args = parser.parse_args()
    
    generator = StoryGenerator(config_file=args.config, material_file=args.material)
    try:
        file_path = generator.run()
        # 避免Unicode编码错误，使用更兼容的字符
        print(f"[SUCCESS]  网文生成成功，保存路径: {file_path}")
    except Exception as e:
        # 避免Unicode编码错误，使用更兼容的字符
        print(f"[ERROR]  网文生成失败: {e}")
        import traceback
        traceback.print_exc()
        exit(1)