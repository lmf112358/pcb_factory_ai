"""
对话API
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter()


class ChatMessage(BaseModel):
    role: str  # user / assistant
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    extracted_data: Optional[dict] = None
    missing_fields: Optional[List[str]] = None


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    自然语言对话接口

    支持：
    - 信息提取
    - 主动追问
    - 矛盾校验
    """
    # TODO: 实现LLM调用
    return ChatResponse(
        reply="收到您的输入，正在处理...",
        session_id=request.session_id or "session_001",
        extracted_data={},
        missing_fields=[],
    )
