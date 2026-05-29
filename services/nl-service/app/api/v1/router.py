"""
API路由聚合
"""

from fastapi import APIRouter
from app.api.v1.endpoints import chat, extraction, intent

api_router = APIRouter()

api_router.include_router(chat.router, prefix="/chat", tags=["对话"])
api_router.include_router(extraction.router, prefix="/extraction", tags=["信息提取"])
api_router.include_router(intent.router, prefix="/intent", tags=["意图识别"])
