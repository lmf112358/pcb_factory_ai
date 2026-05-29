"""
模型管理服务 - FastAPI入口

职责：
- 静态/动态模型CRUD
- 模型版本控制
- 公式执行引擎
- Schema校验
"""

import os
import sys
from contextlib import asynccontextmanager

# 添加shared到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动事件
    print("模型管理服务启动...")
    yield
    # 关闭事件
    print("模型管理服务关闭...")


app = FastAPI(
    title="PCB工厂冷量仿真 - 模型管理服务",
    description="静态/动态模型管理、版本控制、公式执行",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册API路由
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "model-management"}


@app.get("/")
async def root():
    """根路径"""
    return {
        "service": "PCB工厂冷量仿真 - 模型管理服务",
        "version": "1.0.0",
        "docs": "/docs",
    }
