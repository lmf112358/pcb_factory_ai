"""
模型版本管理API
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

router = APIRouter()


class ModelVersionCreate(BaseModel):
    model_type: str  # static / dynamic / factor_table
    version_number: str
    description: Optional[str] = None
    factory_id: Optional[str] = None


class ModelVersionResponse(BaseModel):
    version_id: str
    model_type: str
    version_number: str
    status: str
    created_at: str


@router.post("", response_model=ModelVersionResponse)
async def create_version(version: ModelVersionCreate):
    """创建模型版本"""
    return ModelVersionResponse(
        version_id="version_001",
        model_type=version.model_type,
        version_number=version.version_number,
        status="DRAFT",
        created_at="2026-05-29T00:00:00Z"
    )


@router.get("", response_model=List[ModelVersionResponse])
async def list_versions(
    model_type: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """获取模型版本列表"""
    return []


@router.get("/{version_id}", response_model=ModelVersionResponse)
async def get_version(version_id: str):
    """获取版本详情"""
    raise HTTPException(status_code=404, detail="版本不存在")


@router.post("/{version_id}/lock")
async def lock_version(version_id: str):
    """锁定模型版本"""
    return {"version_id": version_id, "locked": True}


@router.post("/{version_id}/publish")
async def publish_version(version_id: str):
    """发布模型版本"""
    return {"version_id": version_id, "status": "PUBLISHED"}
