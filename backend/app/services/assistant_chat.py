"""운영 도우미 챗 서비스 (FR-AI-02).

Anthropic Python SDK(0.3.x)의 **Text Completions API** 를 사용한다 — 멀티턴 대화를
HUMAN_PROMPT/AI_PROMPT 이어붙이기로 구성하는 legacy 방식이라, SDK 메이저 버전을
올리면 Messages API(messages 배열) 전환이 필요해 ai_description.py 와 함께
이 파일과 테스트가 영향받는다. (변경 영향도 데모: scenario/dependency-upgrade)

ANTHROPIC_API_KEY 가 없으면(로컬 개발/CI) 오프라인 규칙 응답으로 대체한다.
"""

from app.config import settings
from app.schemas.assistant import ChatMessage

# 구 SDK(0.3.x) 기준 기본 모델 — SDK/모델 세대 교체 시 함께 갱신 대상
LLM_MODEL = "claude-2"
MAX_TOKENS_TO_SAMPLE = 500

SYSTEM_CONTEXT = (
    "너는 ShopAdmin 쇼핑몰 백오피스의 운영 도우미다. "
    "상품/주문/회원 관리 화면 사용법과 할인 정책(요구사항서 §3)을 "
    "간결한 한국어로 안내한다. 모르는 내용은 모른다고 답한다."
)


def build_prompt(messages: list[ChatMessage]) -> str:
    """대화 이력을 0.3.x completions 프롬프트 포맷으로 구성한다.

    NOTE: 최신 SDK 의 Messages API 는 system 파라미터와 messages 배열을 받으므로
    이 수동 이어붙이기 방식 전체가 legacy 다.
    """
    import anthropic  # 지연 import — API 키가 없으면 SDK 설치를 요구하지 않는다

    parts = [f"{anthropic.HUMAN_PROMPT} {SYSTEM_CONTEXT}"]
    for message in messages:
        marker = anthropic.HUMAN_PROMPT if message.role == "user" else anthropic.AI_PROMPT
        parts.append(f"{marker} {message.content}")
    parts.append(anthropic.AI_PROMPT)
    return "".join(parts)


def _generate_via_anthropic(messages: list[ChatMessage]) -> str:
    """Anthropic Text Completions API 호출 (SDK 0.3.x 표면)."""
    import anthropic

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    completion = client.completions.create(
        model=LLM_MODEL,
        max_tokens_to_sample=MAX_TOKENS_TO_SAMPLE,
        prompt=build_prompt(messages),
    )
    return completion.completion.strip()


def _fallback_reply(messages: list[ChatMessage]) -> str:
    """API 키가 없을 때 사용하는 오프라인 규칙 응답(데모/테스트용)."""
    last = messages[-1].content
    if "할인" in last:
        return "할인 정책은 요구사항서 §3을 따릅니다 — GOLD 5%, VIP 10%, 쿠폰과 중복 시 유리한 쪽 하나만 적용됩니다."
    if "주문" in last:
        return "주문 관리 화면에서 상태를 PENDING → PAID → SHIPPED → DELIVERED 순서로 변경할 수 있습니다."
    if "상품" in last:
        return "상품 관리 화면에서 등록/수정과 AI 소개 문구 생성(FR-AI-01)이 가능합니다."
    return "ShopAdmin 운영 도우미입니다. 상품·주문·회원 관리나 할인 정책에 대해 물어보세요."


def chat(messages: list[ChatMessage]) -> tuple[str, str]:
    """도우미 응답과 생성 출처("anthropic" | "fallback")를 반환한다."""
    if not settings.anthropic_api_key:
        return _fallback_reply(messages), "fallback"
    return _generate_via_anthropic(messages), "anthropic"
