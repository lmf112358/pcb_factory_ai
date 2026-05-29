from fastapi import APIRouter
from app.api.v1.endpoints import adapter, transform, buffer

api_router = APIRouter()

api_router.include_router(adapter.router, prefix="/adapter", tags=["协议适配"])
api_router.include_router(transform.router, prefix="/transform", tags=["数据转换"])
api_router.include_router(buffer.router, prefix="/buffer", tags=["断线缓存"])
