"""
仿真引擎 - 实时计算服务

职责：
- 基于Redis缓存的内存计算
- 响应动态事件重算
- 单次重算≤2秒
"""

import os
import sys
from contextlib import asynccontextmanager

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../.."))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("仿真引擎(实时)启动...")
    yield
    print("仿真引擎(实时)关闭...")


app = FastAPI(
    title="PCB工厂冷量仿真 - 实时计算引擎",
    description="基于Redis缓存的内存计算服务",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "simulation-realtime"}
