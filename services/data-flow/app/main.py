"""
数据流服务

职责：
- 协议适配器（Modbus/OPC UA）
- 数据清洗/校验
- 事件转换/发布
- 断线缓存/补传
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
    print("数据流服务启动...")
    yield
    print("数据流服务关闭...")


app = FastAPI(
    title="PCB工厂冷量仿真 - 数据流服务",
    description="协议适配、数据清洗、事件转换、断线缓存",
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
    return {"status": "healthy", "service": "data-flow"}
