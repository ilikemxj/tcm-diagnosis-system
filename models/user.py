"""
用户模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Enum, DateTime
from database.db_connection import Base

class User(Base):
    __tablename__ = 'users'
    
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50), nullable=False)
    user_type = Column(Enum('医生', '系统管理员', '研究员'), nullable=False, default='医生')
    title = Column(String(50))
    hospital = Column(String(100))
    email = Column(String(100))
    phone = Column(String(20))
    created_at = Column(DateTime, default=datetime.now)
    last_login = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'real_name': self.real_name,
            'user_type': self.user_type,
            'title': self.title,
            'hospital': self.hospital,
            'email': self.email,
            'phone': self.phone,
            'last_login': self.last_login.strftime('%Y-%m-%d %H:%M:%S') if self.last_login else None
        }
    def set_password(self, password):
        """设置密码（简化版本）"""
        # 临时使用简单加密，后面再完善
        import hashlib
        self.password_hash = hashlib.md5(password.encode()).hexdigest()
    
    def check_password(self, password):
        """验证密码 - 使用bcrypt"""
        if not self.password_hash:
            return False
        
        try:
            import bcrypt
            # 检查是否是有效的bcrypt哈希
            if self.password_hash.startswith('$2'):
                # 使用bcrypt验证
                return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
            else:
                # 如果不是bcrypt，回退到简单验证（用于测试）
                return self.password_hash == password
                
        except ImportError:
            # 如果没有安装bcrypt，使用简单验证
            print("警告: bcrypt模块未安装，使用简单验证")
            return self.password_hash == password
        except Exception as e:
            print(f"密码验证出错: {e}")
            return False
    
    def to_dict(self):
        """转换为字典（移除敏感信息）"""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'real_name': self.real_name,
            'user_type': self.user_type,
            'title': self.title,
            'hospital': self.hospital,
            'email': self.email,
            'phone': self.phone,
            'last_login': self.last_login.strftime('%Y-%m-%d %H:%M:%S') if self.last_login else None
        }