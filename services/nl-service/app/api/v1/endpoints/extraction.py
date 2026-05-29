"""
信息提取API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

router = APIRouter()


class ExtractionRequest(BaseModel):
    text: str
    context: Optional[str] = None


class ExtractedField(BaseModel):
    field: str
    value: Any
    confidence: float


class Conflict(BaseModel):
    field: str
    user_value: Any
    suggested: Any
    reason: str


class ExtractionResponse(BaseModel):
    extracted: Dict[str, Any]
    missing: List[str]
    conflicts: List[Conflict]
    confidence: float


@router.post("", response_model=ExtractionResponse)
async def extract_information(request: ExtractionRequest):
    """
    从自然语言文本中提取结构化信息

    目标准确率：≥95%
    """
    # TODO: 实现LLM提取逻辑
    return ExtractionResponse(
        extracted={},
        missing=[],
        conflicts=[],
        confidence=0.0,
    )
