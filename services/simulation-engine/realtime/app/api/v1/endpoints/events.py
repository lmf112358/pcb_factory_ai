"""
事件处理API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()


class EventRequest(BaseModel):
    event_type: str  # weather / production / equipment
    data: Dict[str, Any]


@router.post("")
async def handle_event(request: EventRequest):
    """
    处理动态事件，触发重算

    事件类型：
    - weather: 气象数据变化
    - production: 生产负荷变化
    - equipment: 设备状态变化
    """
    # TODO: 实现事件处理逻辑
    return {"status": "received", "event_type": request.event_type}
