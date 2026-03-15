import os
import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime

class NewsCrawler:
    def __init__(self, config_file='config.json'):
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        self.storage_dir = self.config['storage_dir']
        self.platforms = self.config['platforms']
        self.max_events = self.config['max_events_per_platform']
    
    def create_directory(self):
        today = datetime.now().strftime('%Y-%m-%d')
        dir_path = os.path.join(self.storage_dir, today)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
        return dir_path
    
    def crawl_baidu(self, url):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.encoding = 'utf-8'
            
            # 保存网页内容以便分析
            with open('baidu.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            # 从HTML中提取JSON数据
            import re
            match = re.search(r'<!--s-data:(.*?)-->', response.text, re.DOTALL)
            if match:
                json_str = match.group(1)
                data = json.loads(json_str)
                events = []
                # 提取热点新闻
                for card in data.get('data', {}).get('cards', []):
                    if card.get('component') == 'hotList':
                        for item in card.get('content', [])[:self.max_events]:
                            title = item.get('word', '')
                            desc = item.get('desc', '')
                            hot_score = item.get('hotScore', '')
                            if title:
                                events.append({
                                    'id': f"baidu_{item.get('index', '')}",
                                    'platform': 'baidu',
                                    'title': title,
                                    'description': desc,
                                    'timestamp': datetime.now().isoformat(),
                                    'category': 'news',
                                    'hot_value': hot_score
                                })
                print(f"百度新闻找到 {len(events)} 个热点")
                return events
            else:
                print("未找到百度新闻数据")
                return []
        except Exception as e:
            print(f"抓取百度新闻失败: {e}")
            return []
    
    def crawl_weibo(self, url):
        try:
            # 尝试使用微博的移动版API，可能更容易抓取
            api_url = "https://weibo.com/ajax/statuses/hot_band"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Connection': 'keep-alive',
                'Referer': 'https://weibo.com/',
                'X-Requested-With': 'XMLHttpRequest'
            }
            response = requests.get(api_url, headers=headers, timeout=10)
            response.encoding = 'utf-8'
            
            # 保存API响应以便分析
            with open('weibo_api.json', 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            data = response.json()
            events = []
            # 提取热点新闻
            if data.get('ok') == 1:
                for i, item in enumerate(data.get('data', {}).get('band_list', [])[:self.max_events]):
                    title = item.get('word', '')
                    desc = item.get('desc', '')
                    hot_value = item.get('num', '')
                    if title:
                        events.append({
                            'id': f"weibo_{i}",
                            'platform': 'weibo',
                            'title': title,
                            'description': desc,
                            'timestamp': datetime.now().isoformat(),
                            'category': 'news',
                            'hot_value': hot_value
                        })
            print(f"微博新闻找到 {len(events)} 个热点")
            return events
        except Exception as e:
            print(f"抓取微博新闻失败: {e}")
            return []
    
    def crawl_toutiao(self, url):
        try:
            # 尝试使用头条的API，可能更容易抓取
            api_url = "https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Connection': 'keep-alive',
                'Referer': 'https://www.toutiao.com/',
                'X-Requested-With': 'XMLHttpRequest'
            }
            response = requests.get(api_url, headers=headers, timeout=10)
            response.encoding = 'utf-8'
            
            # 保存API响应以便分析
            with open('toutiao_api.json', 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            data = response.json()
            events = []
            # 提取热点新闻
            for item in data.get('data', [])[:self.max_events]:
                title = item.get('Title', '')
                hot_value = item.get('HotValue', '')
                if title:
                    events.append({
                        'id': f"toutiao_{item.get('ClusterId', '')}",
                        'platform': 'toutiao',
                        'title': title,
                        'description': '',
                        'timestamp': datetime.now().isoformat(),
                        'category': 'news',
                        'hot_value': hot_value
                    })
            print(f"头条新闻找到 {len(events)} 个热点")
            return events
        except Exception as e:
            print(f"抓取头条新闻失败: {e}")
            return []
    
    def crawl_news(self):
        all_events = []
        seen_titles = set()
        
        for platform in self.platforms:
            if platform['enabled']:
                platform_name = platform['name']
                url = platform['url']
                
                if platform_name == 'baidu':
                    events = self.crawl_baidu(url)
                elif platform_name == 'weibo':
                    events = self.crawl_weibo(url)
                elif platform_name == 'toutiao':
                    events = self.crawl_toutiao(url)
                else:
                    events = []
                
                # 去重处理
                for event in events:
                    title = event.get('title', '')
                    if title and title not in seen_titles:
                        seen_titles.add(title)
                        all_events.append(event)
        
        return all_events
    
    def format_for_llm(self, events):
        formatted_events = []
        for event in events:
            formatted = f"# 事件ID: {event['id']}\n"
            formatted += f"## 平台: {event['platform']}\n"
            formatted += f"## 标题: {event['title']}\n"
            if event.get('description'):
                formatted += f"## 描述: {event['description']}\n"
            formatted += f"## 时间: {event['timestamp']}\n"
            formatted += f"## 分类: {event['category']}\n"
            if event.get('hot_value'):
                formatted += f"## 热度: {event['hot_value']}\n"
            formatted += "\n"
            formatted_events.append(formatted)
        return '\n'.join(formatted_events)
    
    def save_to_file(self, events):
        dir_path = self.create_directory()
        timestamp = datetime.now().strftime('%H-%M-%S')
        file_path = os.path.join(dir_path, f'hot_news_{timestamp}.txt')
        
        formatted_content = self.format_for_llm(events)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(formatted_content)
        
        return file_path
    
    def run(self):
        events = self.crawl_news()
        if events:
            file_path = self.save_to_file(events)
            print(f"新闻事件已保存到: {file_path}")
        else:
            print("未抓取到任何新闻事件")

if __name__ == "__main__":
    crawler = NewsCrawler()
    crawler.run()