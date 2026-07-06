"""
系统配置文件 - 简化版
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """基础配置"""
    # 应用配置 - 必须设置secret_key
    SECRET_KEY = os.getenv('SECRET_KEY', 'tcm-system-secret-key-2024-change-this-in-production')
    DEBUG = os.getenv('DEBUG', 'True') == 'True'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # 数据库配置 - 从环境变量读取，参考 .env.example
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    DB_USER = os.getenv('DB_USER', 'demosql')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'change-me-in-env')
    DB_NAME = os.getenv('DB_NAME', 'demosql')

    # 数据库连接 URI
    DATABASE_URI = os.getenv('DATABASE_URI',
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4")
    
    # 文件上传配置
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static/uploads/images')
    TEMP_FOLDER = os.path.join(BASE_DIR, 'static/uploads/temp')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    
    # 辨证模型参数
    DIAGNOSIS_THRESHOLD = 0.6  # 置信度阈值