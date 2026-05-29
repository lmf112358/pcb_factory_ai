"""
车间管理API
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

router = APIRouter()


class WorkshopCreate(BaseModel):
    factory_id: str
    name: str
    area: float
    height: float
    enclosure_type: str
    has_insulation: bool = False
    exterior_wall_orientation: str


class WorkshopResponse(BaseModel):
    workshop_id: str
    factory_id: str
    name: str
    area: float
    created_at: str


@router.post("", response_model=WorkshopResponse)
async def create_workshop(workshop: WorkshopCreate):
    """创建车间"""
    return WorkshopResponse(
        workshop_id="workshop_001",
        factory_id=workshop.factory_id,
        name=workshop.name,
        area=workshop.area,
        created_at="2026-05-29T00:00:00Z"
    )


@router.get("", response_model=List[WorkshopResponse])
async def list_workshops(
    factory_id: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """获取车间列表"""
    return []


@router.get("/{workshop_id}", response_model=WorkshopResponse)
async def get_workshop(workshop_id: str):
    """获取车间详情"""
    raise HTTPException(status_code=404, detail="车间不存在")
