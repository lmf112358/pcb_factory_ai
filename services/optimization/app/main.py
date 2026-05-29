"""
优化调度服务

职责：
- 冷源设备组合优化
- 负荷分配策略生成
- 控制指令下发
"""

import os
import sys
from contextlib import asynccontextmanager

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("优化调度服务启动...")
    yield
    print("优化调度服务关闭...")


app = FastAPI(
    title="PCB工厂冷量仿真 - 优化调度服务",
    description="设备组合优化、负荷分配、指令生成",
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
    return {"status": "healthy", "service": "optimization"}
