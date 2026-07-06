"""
初始化数据库和测试数据
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import Config
import pymysql

def init_database():
    """初始化数据库结构"""
    print("开始初始化数据库...")
    
    try:
        # 创建数据库（如果不存在）
        conn = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            charset='utf8mb4'
        )
        
        cursor = conn.cursor()
        
        # 创建数据库
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS demosql CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"✅ 数据库 demosql 已创建或已存在")
        
        cursor.close()
        conn.close()
        
        # 导入数据库模型并创建表
        from database.db_connection import engine, Base
        import models
        
        Base.metadata.create_all(bind=engine)
        print("✅ 数据库表已创建")
        
        # 插入初始数据
        insert_initial_data()
        
        print("🎉 数据库初始化完成！")
        
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        import traceback
        traceback.print_exc()

def insert_initial_data():
    """插入初始数据"""
    from database.db_connection import db_session
    from models.user import User
    from models.patient import Patient
    from models.medical_record import MedicalRecord
    from models.diagnosis import SyndromeType, Symptom
    
    try:
        # 1. 创建管理员用户
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                password='admin123',  # 在实际应用中应该加密
                real_name='系统管理员',
                user_type='系统管理员',
                title='管理员'
            )
            db_session.add(admin)
        
        # 2. 创建医生用户
        if not User.query.filter_by(username='doctor1').first():
            doctor = User(
                username='doctor1',
                password='doctor123',
                real_name='张医生',
                user_type='医生',
                title='主治医师',
                hospital='南京中医药大学附属医院'
            )
            db_session.add(doctor)
        
        # 3. 插入证型数据
        syndrome_types = [
            {'code': 'YX01', 'name': '阴虚证', 'category': '气血津液辨证'},
            {'code': 'YX02', 'name': '阳虚证', 'category': '气血津液辨证'},
            {'code': 'QX01', 'name': '气虚证', 'category': '气血津液辨证'},
            {'code': 'QX02', 'name': '血虚证', 'category': '气血津液辨证'},
            {'code': 'SF01', 'name': '风寒证', 'category': '八纲辨证'},
            {'code': 'SF02', 'name': '风热证', 'category': '八纲辨证'},
            {'code': 'ZANG01', 'name': '肝郁气滞证', 'category': '脏腑辨证'},
        ]
        
        for data in syndrome_types:
            if not SyndromeType.query.filter_by(syndrome_code=data['code']).first():
                syndrome = SyndromeType(**data)
                db_session.add(syndrome)
        
        # 4. 插入症状数据
        symptoms = [
            {'code': 'ZX01', 'name': '五心烦热', 'category': '全身症状'},
            {'code': 'ZX02', 'name': '潮热盗汗', 'category': '全身症状'},
            {'code': 'ZX03', 'name': '畏寒肢冷', 'category': '全身症状'},
            {'code': 'ZX04', 'name': '神疲乏力', 'category': '全身症状'},
            {'code': 'ZX05', 'name': '头晕目眩', 'category': '头面症状'},
            {'code': 'ZX06', 'name': '心悸失眠', 'category': '心胸症状'},
            {'code': 'ZX07', 'name': '食欲不振', 'category': '脾胃症状'},
            {'code': 'ZX08', 'name': '腰膝酸软', 'category': '腰腿症状'},
            {'code': 'ZX09', 'name': '舌红少苔', 'category': '舌象'},
            {'code': 'ZX10', 'name': '舌淡苔白', 'category': '舌象'},
            {'code': 'ZX11', 'name': '脉细数', 'category': '脉象'},
            {'code': 'ZX12', 'name': '脉沉迟', 'category': '脉象'},
        ]
        
        for data in symptoms:
            if not Symptom.query.filter_by(symptom_code=data['code']).first():
                symptom = Symptom(**data)
                db_session.add(symptom)
        
        db_session.commit()
        print("✅ 初始数据已插入")
        
    except Exception as e:
        db_session.rollback()
        print(f"❌ 插入初始数据失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    init_database()