"""
实时计算API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, List, Optional

router = APIRouter()


class RealtimeCalculationRequest(BaseModel):
    factory_id: str
    process_ids: List[str]
    current_factors: Dict[str, float]


class RealtimeCalculationResponse(BaseModel):
    factory_id: str
    process_results: Dict[str, float]
    total_demand: float
    calculation_time_ms: int


@router.post("", response_model=RealtimeCalculationResponse)
async def realtime_calculate(request: RealtimeCalculationRequest):
    """
    实时计算全厂冷量需求

    性能目标：单次重算≤2秒
    """
    # TODO: 实现Redis缓存读取 + 内存计算
    return RealtimeCalculationResponse(
        factory_id=request.factory_id,
        process_results={},
        total_demand=0.0,
        calculation_time_ms=0,
    )
