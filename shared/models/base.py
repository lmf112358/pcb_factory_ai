"""
SQLAlchemy ORM 基础模型

所有数据库模型继承此基类。
"""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Column, String, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

# 创建基类
Base = declarative_base()


class TimestampMixin:
    """时间戳混入类"""
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)


class BaseModel(Base):
    """基础模型类"""
    __abstract__ = True

    id = Column(String(36), primary_key=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)


def get_engine(database_url: str, **kwargs):
    """获取数据库引擎"""
    if database_url.startswith("sqlite"):
        # SQLite 配置
        return create_engine(
            database_url,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
            **kwargs
        )
    return create_engine(database_url, **kwargs)


def get_session_maker(engine):
    """获取会话工厂"""
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db(engine):
    """初始化数据库（创建所有表）"""
    Base.metadata.create_all(bind=engine)


def get_db(session_maker) -> Session:
    """获取数据库会话（依赖注入用）"""
    db = session_maker()
    try:
        yield db
    finally:
        db.close()
