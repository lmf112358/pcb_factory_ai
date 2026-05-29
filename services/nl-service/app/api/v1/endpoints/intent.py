"""
意图识别API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

router = APIRouter()


class IntentRequest(BaseModel):
    text: str


class IntentResponse(BaseModel):
    intent: str  # query / create / update / validate / clarify
    confidence: float
    entities: List[dict]


@router.post("", response_model=IntentResponse)
async def classify_intent(request: IntentRequest):
    """
    识别用户意图

    支持意图：
    - query: 查询
    - create: 创建
    - update: 更新
    - validate: 验证
    - clarify: 追问
    """
    # TODO: 实现意图识别逻辑
    return IntentResponse(
        intent="query",
        confidence=0.95,
        entities=[],
    )
