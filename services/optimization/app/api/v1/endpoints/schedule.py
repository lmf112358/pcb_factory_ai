"""
调度计划API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

router = APIRouter()


class ScheduleRequest(BaseModel):
    factory_id: str
    start_time: datetime
    end_time: datetime
    demand_forecast: List[float]  # 每小时需求预测


class ScheduleResponse(BaseModel):
    factory_id: str
    schedule: List[dict]  # 每小时设备启停计划
    total_energy: float
    estimated_cost: float


@router.post("", response_model=ScheduleResponse)
async def generate_schedule(request: ScheduleRequest):
    """
    生成设备运行调度计划

    考虑：
    - 电价峰谷
    - 设备启停成本
    - 负荷平衡
    """
    # TODO: 实现调度计划生成
    return ScheduleResponse(
        factory_id=request.factory_id,
        schedule=[],
        total_energy=0.0,
        estimated_cost=0.0,
    )
