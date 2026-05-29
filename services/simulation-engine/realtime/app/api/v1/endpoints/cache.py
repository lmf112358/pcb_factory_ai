"""
缓存管理API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class CacheUpdateRequest(BaseModel):
    key: str
    value: float
    ttl: Optional[int] = 86400  # 默认24小时


@router.post("/update")
async def update_cache(request: CacheUpdateRequest):
    """更新Redis缓存"""
    # TODO: 实现Redis写入
    return {"status": "updated", "key": request.key}


@router.get("/{key}")
async def get_cache(key: str):
    """获取缓存值"""
    # TODO: 实现Redis读取
    return {"key": key, "value": None}
