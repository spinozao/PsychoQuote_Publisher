# main.py

import json
import random
import os
import requests  # 用于 API 调用（小红书、图片生成）
import time      # 用于重试等待
from PIL import Image, ImageDraw, ImageFont, ImageFilter # Pillow 库导入

# ===============================================
# 步骤 1: 配置常量 (Configuration Constants)
# ⚠️ 实际应用中这些信息应从环境变量读取
# ===============================================

# --- 小红书 API 凭证 (占位符) ---
XHS_APP_ID = "000000" 
XHS_ACCESS_TOKEN = "your_placeholder_token_for_testing"

# --- 图片生成 API (占位符) ---
SD_API_ENDPOINT = "https://api.example.com/stable_diffusion/generate" 
SD_API_KEY = "your_placeholder_sd_key"

# --- 错误通知邮箱配置 (占位符) ---
ADMIN_EMAIL = "your_real_email@example.com"
SENDER_EMAIL = "sender@example.com"
SENDER_PASSWORD = "smtp_password" 
SMTP_SERVER = "smtp.example.com"
SMTP_PORT = 587

# --- 头像文件路径映射 ---
# ⚠️ 注意：运行前请在 assets 文件夹中放入这四张大师的头像图片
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
        # 随机选择一条金句
        selected_quote = random.choice(quotes)
        return selected_quote
    except FileNotFoundError:
        print(f"错误：未找到文件 {filepath}")
        # 创建 data 文件夹 (如果它不存在)
        if not os.path.exists("data"):
            os.makedirs("data")
        print("请在 data 文件夹内创建 quotes.json 文件并填充内容。")
        return None
    except Exception as e:
        print(f"加载数据时出错：{e}")
        return None

def generate_image(quote_data, output_path="assets/temp_image.png"):
    """
    使用 Pillow 库生成一张符合小红书风格的占位图（模拟图片生成结果）。
    """
    print(f"--- 正在使用 PIL 模拟图片生成：{quote_data['master']} 的金句 ---")

    # 1. 创建莫兰迪色背景
    width, height = 720, 900  # 小红书常用的 4:5 比例
    morandi_color = "#C8D0D6" # 淡灰蓝
    img = Image.new('RGB', (width, height), color=morandi_color)
    draw = ImageDraw.Draw(img)

    # 2. 设置字体和内容
    # 字体路径：您可能需要根据您的系统调整
    try:
        # 尝试加载中文字体，如果找不到，会使用默认
        font_cn_path = "C:/Windows/Fonts/simhei.ttf" # 常用黑体路径
        font_cn = ImageFont.truetype(font_cn_path, 40)
        font_en = ImageFont.truetype(font_cn_path, 24)
        font_master = ImageFont.truetype(font_cn_path, 30)
    except IOError:
        # 如果找不到指定字体，使用默认字体 (可能不支持中文)
        print("警告：未找到指定中文字体，使用 PIL 默认字体。")
        font_cn = ImageFont.load_default() 
        font_en = ImageFont.load_default() 
        font_master = ImageFont.load_default() 

    # 3. 绘制中文金句 (大字号，黑色)
    text_cn = quote_data['chinese_translation']
    # 简单的文本换行处理（实际项目中需要更复杂的算法）
    def wrap_text(text, font, max_width):
        lines = []
        for line in text.split('\n'):
            if draw.textlength(line, font=font) <= max_width:
                lines.append(line)
            else:
                words = list(line) # 简单地按字拆分
                current_line = ""
                for word in words:
                    # 使用 textlength 来检查宽度
                    if draw.textlength(current_line + word, font=font) <= max_width:
                        current_line += word
                    else:
                        lines.append(current_line)
                        current_line = word
                lines.append(current_line)
        return '\n'.join(lines)
    
    wrapped_cn = wrap_text(text_cn, font_cn, width - 100)
    draw.multiline_text((50, 80), wrapped_cn, fill="black", font=font_cn, spacing=15)

    # 4. 绘制英文原句和出处 (小字号)
    text_en_source = f"{quote_data['english_quote']}\n— 《{quote_data['source']}》"
    draw.multiline_text((50, 450), text_en_source, fill="black", font=font_en, spacing=8)
    
    # 5. 绘制名人头像占位 (右下角)
    avatar_path = MASTER_AVATARS.get(quote_data['master'])
    
    # 确保 assets 文件夹存在
    if not os.path.exists("assets"):
        os.makedirs("assets")

    if avatar_path and os.path.exists(avatar_path):
        try:
            # 动态加载和缩放大师头像
            avatar_img = Image.open(avatar_path).convert("RGBA")
            avatar_size = 300
            avatar_img = avatar_img.resize((avatar_size, avatar_size))
            
            # 放置在右下角
            position_x = width - avatar_size - 30
            position_y = height - avatar_size - 30
            img.paste(avatar_img, (position_x, position_y), avatar_img)

        except Exception as e:
            print(f"加载或处理头像失败: {e}，将使用文本占位。")
            draw.text((width - 200, height - 100), f"[{quote_data['master']} 头像占位]", fill="black", font=font_master)
    else:
         # 如果头像文件不存在，用文字占位
        draw.text((width - 250, height - 150), f"[{quote_data['master']} - 请添加头像]", fill="black", font=font_master)


    # 6. 保存图片到 assets 文件夹
    img.save(output_path)
    print(f"图片生成成功，保存至：{output_path}")
    return output_path

def post_to_xiaohongshu(image_path, quote_data):
    """
    接入小红书API，上传图片并发布笔记。（目前为伪代码）
    """
    print("--- 正在发布小红书笔记 (伪代码执行) ---")
    
    # 构造发布文案 (内省和专业化版本)
    prefix = "🔍 今日深层剖析：来自心理学大师的洞见。"
    postfix = "内省环节：这句话让你联想到了自己的哪个**情结**或**潜意识投射**？在评论区进行探讨。"
    hashtags = f"#心理学 #名人名言 #人生哲学 #{quote_data['master']} #深度思考"
    
    content = f"{prefix}\n\n【{quote_data['chinese_translation']}】\n\n（出自：《{quote_data['source']}》）\n\n{postfix}\n\n{hashtags}"
    
    try:
        # 步骤 1: 上传图片 (API 伪代码)
        # response = requests.post(XHS_UPLOAD_API, headers={'Authorization': f'Bearer {XHS_ACCESS_TOKEN}', ...})
        
        # 步骤 2: 发布笔记 (API 伪代码)
        # publish_response = requests.post(XHS_PUBLISH_API, json={'content': content, ...})

        # 假设：发布成功
        print(f"✅ 笔记发布成功！大师：{quote_data['master']}")
        return True
    except Exception as e:
        print(f"小红书发布失败: {e}")
        return False

def send_alert_email(subject, body):
    """
    发送邮件通知管理员（目前为伪代码）
    """
    print(f"🚨 发送通知邮件：主题：{subject}")
    # 实际代码需要配置SMTP服务器、用户名和密码

# ===============================================
# 步骤 3: 主程序入口 (Main Execution Logic)
# ===============================================

def main():
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            # 1. 获取金句
            quote_data = load_quotes()
            # 检查数据是否加载成功
            if not quote_data:
                # 如果数据加载失败，并且是 FileNotFoundError，我们不重试，直接退出并提示用户
                if os.path.exists("data") and not os.path.exists("data/quotes.json"):
                    print("致命错误：quotes.json 文件缺失，无法继续运行。请先填充数据。")
                else:
                    raise Exception("数据加载失败。")
                return # 退出主程序

            # 2. 生成图片
            image_path = generate_image(quote_data)
            if not image_path:
                raise Exception("图片生成失败。")
            
            # 3. 发布小红书
            if post_to_xiaohongshu(image_path, quote_data):
                print("--- 任务链全部成功完成！---")
                return # 成功，退出函数
            else:
                # 只有当 post_to_xiaohongshu 失败时，才会触发重试
                raise Exception("小红书发布失败。")
                
        except Exception as e:
            print(f"❌ 第 {attempt + 1} 次尝试失败：{e}")
            if attempt < max_retries - 1:
                print("等待 10 秒后重试...")
                time.sleep(10) # 重试等待时间
            else:
                # 达到最大重试次数，发送通知
                print("!!! 任务最终失败，发送通知 !!!")
                send_alert_email("【PsychoQuote Publisher】自动发布失败", str(e))
                return # 任务最终失败，退出

if __name__ == "__main__":
    main()