from fastapi import APIRouter
from app.api.v1.endpoints import optimize, dispatch, schedule

api_router = APIRouter()

api_router.include_router(optimize.router, prefix="/optimize", tags=["优化计算"])
api_router.include_router(dispatch.router, prefix="/dispatch", tags=["指令下发"])
api_router.include_router(schedule.router, prefix="/schedule", tags=["调度计划"])
