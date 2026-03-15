# 热点网文管理系统部署指南

## 1. 环境要求

### 1.1 硬件要求
- CPU: 至少 2 核心
- 内存: 至少 4GB
- 存储空间: 至少 10GB

### 1.2 软件要求
- Python 3.7+
- pip
- 网络连接（用于抓取热点信息和调用大模型API）

## 2. 安装步骤

### 2.1 克隆代码仓库
```bash
git clone <仓库地址>
cd hot_novels_app
```

### 2.2 安装依赖
```bash
pip install requests beautifulsoup4
```

### 2.3 配置文件

#### 2.3.1 配置热点抓取
编辑 `config.json` 文件：
```json
{
    "storage_dir": "news_data",
    "max_events_per_platform": 5,
    "platforms": [
        {
            "name": "baidu",
            "url": "https://www.baidu.com",
            "enabled": true
        },
        {
            "name": "weibo",
            "url": "https://weibo.com",
            "enabled": true
        },
        {
            "name": "toutiao",
            "url": "https://www.toutiao.com",
            "enabled": true
        }
    ]
}
```

#### 2.3.2 配置网文生成
编辑 `config_story.json` 文件，配置大模型API密钥：
```json
{
    "storage_dir": "story_data",
    "input_dir": "news_data",
    "model": {
        "type": "doubao",
        "doubao": {
            "api_key": "YOUR_DOBAO_API_KEY",
            "api_endpoint": "https://ark.cn-beijing.volces.com/api/v3/chat/completions",
            "model_name": "doubao-seed-1-6-lite-251015"
        }
    },
    "story": {
        "style": "仙侠修真",
        "word_count": 2000,
        "title": "仙侠风云录",
        "chapter": "第一章"
    },
    "prompt": {
        "template": "请根据以下热点事件，创作一篇{style}风格的网络小说章节，字数约{word_count}字。\n\n## 热点事件\n{events}\n\n## 创作要求\n1. 风格：{style}\n2. 字数：约{word_count}字\n3. 标题：《{title}》{chapter}\n4. 内容要连贯，有情节发展，有悬念\n5. 结尾要留有悬念，为下一章做铺垫\n\n请开始创作："
    },
    "serial_format": true
}
```

### 2.4 启动服务器
```bash
python start_server.py
```

服务器将在 `http://localhost:8000` 上运行。

## 3. 访问前端管理页面

打开浏览器，访问：
```
http://localhost:8000/frontend/index.html
```

## 4. 系统功能

### 4.1 热点信息管理
- 点击「抓取热点」按钮，系统会自动抓取各大平台的热点信息
- 抓取完成后，热点文件会显示在文件列表中
- 选择文件后，可以查看和编辑热点内容
- 点击「保存修改」按钮，保存修改后的内容

### 4.2 网文管理
- 选择素材文件（热点文件或自定义素材）
- 点击「生成网文」按钮，系统会调用大模型生成网文
- 生成完成后，网文内容会显示在文本框中
- 点击「保存修改」按钮，保存修改后的网文

## 5. 目录结构

```
hot_novels_app/
├── frontend/            # 前端代码
│   └── index.html       # 前端管理页面
├── news_data/           # 热点信息存储目录
│   └── YYYY-MM-DD/      # 按日期存储的热点文件
├── story_data/          # 网文存储目录
│   └── YYYY-MM-DD/      # 按日期存储的网文文件
├── config.json          # 热点抓取配置
├── config_story.json    # 网文生成配置
├── main.py              # 热点抓取脚本
├── main_story.py        # 网文生成脚本
├── server.py            # HTTP服务器
├── start_server.py      # 启动脚本
└── DEPLOYMENT.md        # 部署文档
```

## 6. 故障排查

### 6.1 热点抓取失败
- 检查网络连接
- 检查平台API是否可访问
- 查看控制台输出的错误信息

### 6.2 网文生成失败
- 检查大模型API密钥是否正确
- 检查网络连接
- 查看控制台输出的错误信息

### 6.3 服务器启动失败
- 检查端口是否被占用
- 检查Python版本是否符合要求
- 查看控制台输出的错误信息

## 7. 安全注意事项

- 不要将API密钥提交到版本控制系统
- 定期更新API密钥
- 限制服务器访问权限
- 监控系统日志，及时发现异常
