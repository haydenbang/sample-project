"""운영 도우미 챗 스키마. docs/api-spec.md §5 매핑."""

from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)


class ChatRequest(BaseModel):
    """대화 이력 전체를 보낸다(서버 무상태 — 세션 저장 없음)."""

    messages: list[ChatMessage] = Field(min_length=1, max_length=20)


class ChatReply(BaseModel):
    reply: str
    source: Literal["anthropic", "fallback"]
