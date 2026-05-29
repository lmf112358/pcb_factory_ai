"""
断线缓存API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

router = APIRouter()


class BufferEntry(BaseModel):
    timestamp: datetime
    register_address: str
    value: float
    priority: int = 1  # 1=高(控制指令), 2=中, 3=低


@router.post("/store")
async def store_buffer(entry: BufferEntry):
    """存储断线缓存"""
    # TODO: 实现SQLite本地缓存
    return {"status": "stored", "timestamp": entry.timestamp}


@router.post("/flush")
async def flush_buffer(connection_id: str):
    """网络恢复后补传"""
    # TODO: 实现按序补传
    return {"status": "flushed", "connection_id": connection_id}
