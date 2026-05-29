"""
优化计算API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict

router = APIRouter()


class Equipment(BaseModel):
    equipment_id: str
    capacity: float
    cop: float
    min_load: float
    max_load: float


class OptimizationRequest(BaseModel):
    factory_id: str
    total_demand: float
    equipments: List[Equipment]


class OptimizationResult(BaseModel):
    factory_id: str
    assignments: Dict[str, float]  # equipment_id -> load
    total_cost: float
    total_energy: float
    solve_time_ms: int


@router.post("", response_model=OptimizationResult)
async def optimize_equipment(request: OptimizationRequest):
    """
    冷源设备组合优化

    使用OR-Tools求解最优负荷分配
    目标：总能耗最低 or 总成本最低
    """
    # TODO: 实现OR-Tools优化逻辑
    return OptimizationResult(
        factory_id=request.factory_id,
        assignments={},
        total_cost=0.0,
        total_energy=0.0,
        solve_time_ms=0,
    )
