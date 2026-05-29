"""
数据转换API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()


class TransformRequest(BaseModel):
    raw_data: Dict[str, Any]
    source_type: str  # scada / mes / weather


@router.post("")
async def transform_data(request: TransformRequest):
    """
    将原始数据转换为标准事件格式

    输出格式对齐《统一参数字典》
    """
    # TODO: 实现数据转换逻辑
    return {
        "event_type": request.source_type,
        "transformed": True,
        "data": request.raw_data,
    }
