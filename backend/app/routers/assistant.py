"""운영 도우미 챗 라우터. docs/api-spec.md §5 매핑."""

from fastapi import APIRouter, Depends

from app.common.deps import get_current_user
from app.models.user import User
from app.schemas.assistant import ChatReply, ChatRequest
from app.services import assistant_chat

router = APIRouter(prefix="/api/assistant", tags=["assistant"])


@router.post("/chat", response_model=ChatReply)
def chat(body: ChatRequest, _user: User = Depends(get_current_user)) -> ChatReply:
    reply, source = assistant_chat.chat(body.messages)
    return ChatReply(reply=reply, source=source)
