import os
import time
import configparser
import requests
from datetime import datetime

# ===================== 核心配置加载 =====================
def load_and_verify_config(config_path="doubao_novel.ini"):
    """加载并验证配置文件，不存在则创建"""
    config = configparser.ConfigParser()
    
    # 创建默认配置
    if not os.path.exists(config_path):
        config["DOUBAO_API"] = {
            "api_key": "请替换为你的豆包API密钥",  # 重点：需替换为真实密钥
            "model": "doubao-pro",  # 豆包模型版本
            "api_url": "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
        }
        config["GENERATE_SETTINGS"] = {
            "novel_style": "玄幻修仙，爽文风格，节奏明快，有打脸情节",
            "target_word_count": "2000",
            "serial_title_prefix": "逆天剑尊"
        }
        config["PATH_SETTINGS"] = {
            "source_material_path": "./source_material.txt",  # 素材文件路径
            "output_root_dir": "./novel_output"  # 输出根目录
        }
        
        with open(config_path, "w", encoding="utf-8") as f:
            config.write(f)
        
        print(f"⚠️  已创建默认配置文件：{config_path}")
        print("❗  请先打开配置文件，替换【api_key】为你的豆包API密钥后重新运行！")
        exit(0)
    
    # 读取并验证配置
    config.read(config_path, encoding="utf-8")
    if config["DOUBAO_API"]["api_key"] == "请替换为你的豆包API密钥":
        print("❌  错误：未配置豆包API密钥！")
        print("请打开 doubao_novel.ini 文件，填写真实的API密钥。")
        exit(1)
    
    return config

# ===================== 素材文件处理 =====================
def prepare_source_material(source_path):
    """准备素材文件，不存在则创建示例素材"""
    # 如果素材文件不存在，创建示例素材
    if not os.path.exists(source_path):
        sample_content = """
        素材时间线：
        1. 主角林辰在青云宗外门被师兄欺负，意外觉醒祖传剑匣
        2. 剑匣中藏有上古剑魂，主角修为从炼气期直接突破到筑基期
        3. 宗门大比即将开始，欺负主角的师兄想抢夺剑匣，设下陷阱
        4. 主角在后山修炼时遇到神秘老者，获得破阵之法
        """
        with open(source_path, "w", encoding="utf-8") as f:
            f.write(sample_content.strip())
        print(f"📄  素材文件不存在，已创建示例素材：{source_path}")
    
    # 读取素材内容
    with open(source_path, "r", encoding="utf-8") as f:
        content = f.read().strip()
    
    if not content:
        raise ValueError("❌  素材文件内容为空！")
    
    print("✅  素材文件读取成功")
    return content

# ===================== 调用豆包大模型 =====================
def call_doubao_api(config, source_content):
    """调用豆包大模型API生成网文"""
    api_key = config["DOUBAO_API"]["api_key"]
    api_url = config["DOUBAO_API"]["api_url"]
    model = config["DOUBAO_API"]["model"]
    word_count = config["GENERATE_SETTINGS"]["target_word_count"]
    novel_style = config["GENERATE_SETTINGS"]["novel_style"]
    
    # 构造提示词
    prompt = f"""
    请你根据以下素材，创作一篇可连载的网络小说章节：
    【素材内容】
    {source_content}
    
    【创作要求】
    1. 风格要求：{novel_style}
    2. 字数要求：约{word_count}字
    3. 格式要求：
       - 要有章节标题，符合网文连载格式
       - 情节连贯，基于素材时间线展开
       - 结尾留有悬念，方便后续连载
    4. 语言要求：符合网文阅读习惯，通俗易懂，有代入感
    """
    
    # 构造请求头和请求体
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": "你是一位专业的网文作家，擅长创作各类风格的连载网文，熟悉网文的写作节奏和读者喜好"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.8,  # 创作随机性
        "max_tokens": int(int(word_count) * 1.2),  # 预留token余量，确保是整数
        "stream": False
    }
    
    # 发送请求
    print("🔄  正在调用豆包大模型生成网文...")
    print(f"API URL: {api_url}")
    print(f"Model: {model}")
    print(f"Max tokens: {int(int(word_count) * 1.2)}")
    try:
        response = requests.post(api_url, headers=headers, json=data, timeout=60)
        print(f"Response status code: {response.status_code}")
        print(f"Response content: {response.text[:500]}...")
        response.raise_for_status()  # 抛出HTTP错误
        result = response.json()
        print(f"Response JSON: {json.dumps(result, ensure_ascii=False)[:500]}...")
        
        # 提取生成的内容
        novel_content = result["choices"][0]["message"]["content"].strip()
        if not novel_content:
            raise ValueError("大模型返回内容为空")
        
        print("✅  网文生成成功！")
        print(f"Generated content length: {len(novel_content)} characters")
        print(f"First 100 characters: {novel_content[:100]}...")
        return novel_content
    
    except requests.exceptions.Timeout:
        raise Exception("❌  调用超时：连接豆包API超时，请检查网络或API地址")
    except requests.exceptions.HTTPError as e:
        raise Exception(f"❌  API调用失败：{e.response.status_code} - {e.response.text}")
    except Exception as e:
        raise Exception(f"❌  生成网文失败：{str(e)}")

# ===================== 保存网文到本地 =====================
def save_novel_content(config, novel_content):
    """将生成的网文保存到按天创建的目录"""
    # 1. 生成按天的目录
    today = datetime.now().strftime("%Y-%m-%d")
    output_dir = os.path.join(config["PATH_SETTINGS"]["output_root_dir"], today)
    
    # 2. 创建目录（不存在则创建）
    os.makedirs(output_dir, exist_ok=True)
    
    # 3. 生成文件名（前缀+时间戳，避免重复）
    timestamp = int(time.time())
    file_name = f'{config["GENERATE_SETTINGS"]["serial_title_prefix"]}_{today}_{timestamp}.txt'
    save_path = os.path.join(output_dir, file_name)
    
    # 4. 保存文件
    with open(save_path, "w", encoding="utf-8") as f:
        f.write(novel_content)
    
    print(f"📁  网文已保存至：{save_path}")
    return save_path

# ===================== 主程序入口 =====================
def main():
    """程序主执行函数"""
    print("="*50)
    print("      豆包大模型网文生成工具 v1.0")
    print("="*50)
    
    try:
        # 1. 加载配置
        config = load_and_verify_config()
        
        # 2. 读取/创建素材文件
        source_content = prepare_source_material(config["PATH_SETTINGS"]["source_material_path"])
        
        # 3. 调用豆包API生成网文
        novel_content = call_doubao_api(config, source_content)
        
        # 4. 保存网文
        save_path = save_novel_content(config, novel_content)
        
        # 5. 输出完成信息
        print("\n🎉  整个流程执行完成！")
        print(f"📝  生成的网文文件：{save_path}")
        
    except Exception as e:
        print(f"\n❌  程序执行失败：{str(e)}")
        exit(1)

if __name__ == "__main__":
    main()
