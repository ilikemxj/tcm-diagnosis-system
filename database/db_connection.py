"""
数据库连接管理 - 简化版
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# 直接使用你的数据库信息
DATABASE_URI = "mysql+pymysql://demosql:123456@localhost:3306/demosql?charset=utf8mb4"

# 创建数据库引擎
engine = create_engine(
    DATABASE_URI,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=True  # 开启SQL日志，方便调试
)

# 创建数据库会话
db_session = scoped_session(
    sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )
)

# 声明基类
Base = declarative_base()
Base.query = db_session.query_property()

def init_db():
    """初始化数据库"""
    import models
    Base.metadata.create_all(bind=engine)