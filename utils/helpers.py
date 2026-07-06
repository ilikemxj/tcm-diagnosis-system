"""
工具函数
"""
import os
import json
import uuid
from datetime import datetime
from config import Config

def generate_unique_code(prefix=''):
    """生成唯一编码"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_str = uuid.uuid4().hex[:6].upper()
    return f"{prefix}{timestamp}{random_str}"

def save_json(data, filename):
    """保存JSON数据"""
    filepath = os.path.join(Config.TEMP_FOLDER, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return filepath

def load_json(filename):
    """加载JSON数据"""
    filepath = os.path.join(Config.TEMP_FOLDER, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def format_datetime(dt):
    """格式化日期时间"""
    if dt:
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    return ''

def calculate_age(birth_date):
    """计算年龄"""
    if not birth_date:
        return None
    
    today = datetime.now().date()
    age = today.year - birth_date.year
    
    # 调整生日是否已过
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    
    return age

def validate_image_file(file):
    """验证图像文件"""
    if not file:
        return False, '文件为空'
    
    filename = file.filename
    if '.' not in filename:
        return False, '文件无扩展名'
    
    ext = filename.rsplit('.', 1)[1].lower()
    if ext not in Config.ALLOWED_IMAGE_EXTENSIONS:
        return False, f'不支持的文件类型: {ext}'
    
    return True, '验证通过'