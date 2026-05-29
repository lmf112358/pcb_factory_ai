"""
API路由聚合
"""

from fastapi import APIRouter
from app.api.v1.endpoints import calculate, events, cache

api_router = APIRouter()

api_router.include_router(calculate.router, prefix="/calculate", tags=["实时计算"])
api_router.include_router(events.router, prefix="/events", tags=["事件处理"])
api_router.include_router(cache.router, prefix="/cache", tags=["缓存管理"])
