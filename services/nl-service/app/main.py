"""
NL交互服务 - FastAPI入口

职责：
- LLM意图识别
- 信息提取（≥95%准确率）
- 主动追问
- 数据校验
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
    print("NL服务启动...")
    yield
    print("NL服务关闭...")


app = FastAPI(
    title="PCB工厂冷量仿真 - NL交互服务",
    description="LLM驱动的自然语言交互服务",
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
    return {"status": "healthy", "service": "nl-service"}
