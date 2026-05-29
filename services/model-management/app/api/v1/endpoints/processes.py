"""
工序管理API
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

router = APIRouter()


class ProcessCreate(BaseModel):
    """创建工序请求"""
    workshop_id: str
    production_line_id: str
    process_name: str
    product_category: str
    area: float
    height: float
    base_cooling_load_per_sqm: float
    temp_standard: float
    humidity_standard: float
    cleanliness_class: str
    num_personnel: int = 0
    total_lighting_power: float = 0.0
    total_equipment_heat_power: float = 0.0


class ProcessResponse(BaseModel):
    """工序响应"""
    process_id: str
    workshop_id: str
    production_line_id: str
    process_name: str
    product_category: str
    area: float
    base_cooling_load_per_sqm: float
    created_at: str


@router.post("", response_model=ProcessResponse)
async def create_process(process: ProcessCreate):
    """创建工序（最小耗冷单元）"""
    return ProcessResponse(
        process_id="process_001",
        workshop_id=process.workshop_id,
        production_line_id=process.production_line_id,
        process_name=process.process_name,
        product_category=process.product_category,
        area=process.area,
        base_cooling_load_per_sqm=process.base_cooling_load_per_sqm,
        created_at="2026-05-29T00:00:00Z"
    )


@router.get("", response_model=List[ProcessResponse])
async def list_processes(
    workshop_id: Optional[str] = None,
    product_category: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """获取工序列表"""
    return []


@router.get("/{process_id}", response_model=ProcessResponse)
async def get_process(process_id: str):
    """获取工序详情"""
    raise HTTPException(status_code=404, detail="工序不存在")


@router.get("/{process_id}/static-model")
async def get_static_model(process_id: str):
    """获取工序静态模型"""
    return {
        "process_id": process_id,
        "static_cooling_load_normal": 0.0,
        "min_static_cooling_load": 0.0,
        "max_static_cooling_load": 0.0,
    }
