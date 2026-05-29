"""
指令下发API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()


class DispatchCommand(BaseModel):
    factory_id: str
    commands: Dict[str, Any]  # equipment_id -> command


@router.post("")
async def dispatch_commands(command: DispatchCommand):
    """
    下发优化控制指令到PLC/控制系统

    指令格式：
    {
        "chiller_001": {"load": 650},
        "ahu_001": {"temp_setpoint": 22.0}
    }
    """
    # TODO: 实现指令下发逻辑（Kafka / Modbus）
    return {"status": "dispatched", "factory_id": command.factory_id}
