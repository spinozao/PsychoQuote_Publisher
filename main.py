# main.py (切换至微博自动化发布)

import json
import random
import os
import requests
import time
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# 注意：微博发布通常需要用到 oauth2.0 授权，这里仅用伪代码占位

# ===============================================
# 步骤 1: 配置常量 (Configuration Constants)
# ===============================================

# --- 微博 API 凭证 (从 GitHub Secrets/环境变量 读取) ---
WEIBO_APP_KEY = os.environ.get("WEIBO_APP_KEY", "LOCAL_TEST_APP_KEY")
WEIBO_APP_SECRET = os.environ.get("WEIBO_APP_SECRET", "LOCAL_TEST_APP_SECRET")
# 这是发布笔记的核心凭证，需要通过 OAuth 授权获取
WEIBO_ACCESS_TOKEN = os.environ.get("WEIBO_ACCESS_TOKEN", "LOCAL_TEST_TOKEN") 
# 微博发布状态（文本+图片）的 API 接口 (占位)
WEIBO_STATUS_API = "https://api.weibo.com/2/statuses/update.json" 
WEIBO_UPLOAD_API = "https://api.weibo.com/2/statuses/upload_url_text.json" # 用于图文混合发布

# --- 错误通知邮箱配置 ---
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "default_admin@example.com") 
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "sender_bot@example.com")
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD", "smtp_password_placeholder") 
SMTP_SERVER = "smtp.example.com"
SMTP_PORT = 587

# --- 头像文件路径映射 ---
MASTER_AVATARS = {
    "卡尔·荣格": "assets/jung_avatar.png", 
    "西格蒙德·弗洛伊德": "assets/freud_avatar.png",
    "阿尔弗雷德·阿德勒": "assets/adler_avatar.png",
    "亚伯拉罕·马斯洛": "assets/maslow_avatar.png",
}

# ===============================================
# 步骤 2: 核心功能函数定义
# ===============================================

def load_quotes(filepath="data/quotes.json"):
    """加载金句数据，并随机选择一条"""
    print("--- 正在加载金句素材 ---")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            quotes = json.load(f)
        selected_quote = random.choice(quotes)
        return selected_quote
    except FileNotFoundError:
        print(f"错误：未找到文件 {filepath}")
        if not os.path.exists("data"):
            os.makedirs("data")
        return None
    except Exception as e:
        print(f"加载数据时出错：{e}")
        return None

def generate_image(quote_data, output_path="assets/temp_image.png"):
    """
    使用 Pillow 库生成一张符合微博风格的占位图（模拟图片生成结果）。
    风格：中文金句为主，名人头像占位。
    """
    print(f"--- 正在使用 PIL 模拟图片生成：{quote_data['master']} 的金句 ---")

    # 1. 创建背景
    width, height = 900, 900  # 微博常用的 1:1 比例
    bg_color = "#E6E6FA" # 淡紫色
    img = Image.new('RGB', (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # 2. 设置字体和内容
    try:
        font_cn_path = "C:/Windows/Fonts/simhei.ttf" # 常用黑体路径
        font_cn = ImageFont.truetype(font_cn_path, 45)
        font_en = ImageFont.truetype(font_cn_path, 26)
        font_master = ImageFont.truetype(font_cn_path, 30)
    except IOError:
        font_cn = ImageFont.load_default() 
        font_en = ImageFont.load_default() 
        font_master = ImageFont.load_default() 

    # 3. 绘制中文金句 
    text_cn = quote_data['chinese_translation']
    def wrap_text(text, font, max_width):
        lines = []
        for line in text.split('\n'):
            if draw.textlength(line, font=font) <= max_width:
                lines.append(line)
            else:
                words = list(line) 
                current_line = ""
                for word in words:
                    if draw.textlength(current_line + word, font=font) <= max_width:
                        current_line += word
                    else:
                        lines.append(current_line)
                        current_line = word
                lines.append(current_line)
        return '\n'.join(lines)
    
    wrapped_cn = wrap_text(text_cn, font_cn, width - 100)
    draw.multiline_text((50, 80), wrapped_cn, fill="black", font=font_cn, spacing=18)

    # 4. 绘制英文原句和出处 (放在底部)
    text_en_source = f"{quote_data['english_quote']}\n— 《{quote_data['source']}》"
    draw.multiline_text((50, height - 200), text_en_source, fill="gray", font=font_en, spacing=8)
    
    # 5. 绘制名人头像占位 (右下角)
    avatar_path = MASTER_AVATARS.get(quote_data['master'])
    if not os.path.exists("assets"):
        os.makedirs("assets")

    if avatar_path and os.path.exists(avatar_path):
        try:
            avatar_img = Image.open(avatar_path).convert("RGBA")
            avatar_size = 200 # 微博图头像可以小一点
            avatar_img = avatar_img.resize((avatar_size, avatar_size))
            position_x = width - avatar_size - 30
            position_y = height - 150 - avatar_size
            img.paste(avatar_img, (position_x, position_y), avatar_img)
        except Exception as e:
            draw.text((width - 200, height - 100), f"[{quote_data['master']} 头像占位]", fill="black", font=font_master)
    else:
        draw.text((width - 250, height - 150), f"[{quote_data['master']} - 请添加头像]", fill="black", font=font_master)

    img.save(output_path)
    print(f"图片生成成功，保存至：{output_path}")
    return output_path

def post_to_weibo(image_path, quote_data):
    """
    接入微博API，上传图片并发布状态。（目前为伪代码）
    """
    print("--- 正在发布微博状态 (伪代码执行) ---")
    
    # 构造发布文案 (微博风格)
    title = f"#每日一句心理学# 💡 {quote_data['master']} 的深度洞察："
    body = f"『{quote_data['chinese_translation']}』"
    source = f"—— 出自《{quote_data['source']}》"
    call_to_action = "【思考】你认为这句话适用于你生活中的哪个场景？留言告诉我！"
    hashtags = f"#{quote_data['master']}语录 #心理学金句 #人生哲学 #微博每日一图"
    
    content = f"{title}\n\n{body}\n{source}\n\n{call_to_action}\n\n{hashtags}"
    
    try:
        # 实际 API 调用伪代码：
        # Step 1: 构造请求数据，将图片文件和文本内容一起发送
        # files = {'pic': open(image_path, 'rb')}
        # data = {
        #     'access_token': WEIBO_ACCESS_TOKEN,
        #     'status': content
        # }
        # response = requests.post(WEIBO_UPLOAD_API, files=files, data=data)

        # 假设：发布成功
        print(f"✅ 微博状态发布成功！大师：{quote_data['master']}")
        return True
    except Exception as e:
        print(f"微博发布失败: {e}")
        return False

def send_alert_email(subject, body):
    """
    发送邮件通知管理员（目前为伪代码）
    """
    print(f"🚨 发送通知邮件：主题：{subject}")

# ===============================================
# 步骤 3: 主程序入口 (Main Execution Logic)
# ===============================================

def main():
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            # 1. 获取金句
            quote_data = load_quotes()
            if not quote_data:
                # 提示用户 data/quotes.json 缺失
                if not os.path.exists("data/quotes.json"):
                    print("致命错误：quotes.json 文件缺失，请先填充数据。")
                return 

            # 2. 生成图片
            image_path = generate_image(quote_data)
            if not image_path:
                raise Exception("图片生成失败。")
            
            # 3. 发布微博
            if post_to_weibo(image_path, quote_data):
                print("--- 任务链全部成功完成！---")
                return 
            else:
                raise Exception("微博发布失败。")
                
        except Exception as e:
            print(f"❌ 第 {attempt + 1} 次尝试失败：{e}")
            if attempt < max_retries - 1:
                print("等待 10 秒后重试...")
                time.sleep(10)
            else:
                print("!!! 任务最终失败，发送通知 !!!")
                send_alert_email("【PsychoQuote Publisher】自动发布失败", str(e))
                return 

if __name__ == "__main__":
    main()
