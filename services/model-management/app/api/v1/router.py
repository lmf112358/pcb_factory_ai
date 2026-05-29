"""
API路由聚合
"""

from fastapi import APIRouter

from app.api.v1.endpoints import factories, workshops, processes, models, calculations

api_router = APIRouter()

api_router.include_router(factories.router, prefix="/factories", tags=["工厂管理"])
api_router.include_router(workshops.router, prefix="/workshops", tags=["车间管理"])
api_router.include_router(processes.router, prefix="/processes", tags=["工序管理"])
api_router.include_router(models.router, prefix="/models", tags=["模型管理"])
api_router.include_router(calculations.router, prefix="/calculations", tags=["计算引擎"])
