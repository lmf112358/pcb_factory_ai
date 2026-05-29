"""
工厂管理API
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

router = APIRouter()


class FactoryCreate(BaseModel):
    name: str
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    altitude: Optional[float] = None


class FactoryResponse(BaseModel):
    factory_id: str
    name: str
    location: Optional[str]
    created_at: str


@router.post("", response_model=FactoryResponse)
async def create_factory(factory: FactoryCreate):
    """创建工厂"""
    # TODO: 实现数据库操作
    return FactoryResponse(
        factory_id="factory_001",
        name=factory.name,
        location=factory.location,
        created_at="2026-05-29T00:00:00Z"
    )


@router.get("", response_model=List[FactoryResponse])
async def list_factories(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """获取工厂列表"""
    # TODO: 实现数据库查询
    return []


@router.get("/{factory_id}", response_model=FactoryResponse)
async def get_factory(factory_id: str):
    """获取工厂详情"""
    # TODO: 实现数据库查询
    raise HTTPException(status_code=404, detail="工厂不存在")


@router.put("/{factory_id}", response_model=FactoryResponse)
async def update_factory(factory_id: str, factory: FactoryCreate):
    """更新工厂信息"""
    # TODO: 实现数据库更新
    raise HTTPException(status_code=404, detail="工厂不存在")


@router.delete("/{factory_id}")
async def delete_factory(factory_id: str):
    """删除工厂"""
    # TODO: 实现数据库删除
    return {"message": "工厂已删除"}
