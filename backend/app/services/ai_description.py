"""AI 상품 설명 생성 서비스.

Anthropic Python SDK(0.3.x)의 **Text Completions API** 를 사용한다.
SDK 메이저 버전을 올리면 Messages API 전환이 필요해 이 파일과 테스트가 함께 영향받는다.
(변경 영향도 데모: scenario/dependency-upgrade)

ANTHROPIC_API_KEY 가 없으면(로컬 개발/CI) 오프라인 템플릿으로 대체 생성한다.
"""

from app.config import settings
from app.models.product import Product

# 구 SDK(0.3.x) 기준 기본 모델 — SDK/모델 세대 교체 시 함께 갱신 대상
LLM_MODEL = "claude-2"
MAX_TOKENS_TO_SAMPLE = 300


def build_prompt(product: Product) -> str:
    """상품 정보를 프롬프트 텍스트로 구성한다."""
    return (
        "쇼핑몰 상품 페이지에 쓸 간결한 소개 문구를 마크다운으로 작성해줘.\n"
        f"- 상품명: {product.name}\n"
        f"- 카테고리: {product.category}\n"
        f"- 가격: {product.price}원\n"
        "형식: 제목 1줄(굵게), 특징 불릿 3개."
    )


def _generate_via_anthropic(prompt: str) -> str:
    """Anthropic Text Completions API 호출 (SDK 0.3.x 표면).

    NOTE: 최신 SDK 에서는 client.messages.create(Messages API)가 표준이며
    completions 엔드포인트와 HUMAN_PROMPT/AI_PROMPT 프롬프트 포맷,
    max_tokens_to_sample 파라미터, claude-2 모델은 모두 legacy 다.
    """
    import anthropic  # 지연 import — API 키가 없으면 SDK 설치를 요구하지 않는다

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    completion = client.completions.create(
        model=LLM_MODEL,
        max_tokens_to_sample=MAX_TOKENS_TO_SAMPLE,
        prompt=f"{anthropic.HUMAN_PROMPT} {prompt}{anthropic.AI_PROMPT}",
    )
    return completion.completion.strip()


def _fallback_description(product: Product) -> str:
    """API 키가 없을 때 사용하는 오프라인 템플릿(데모/테스트용)."""
    return "\n".join(
        [
            f"**{product.name}**",
            "",
            f"- {product.category} 카테고리의 인기 상품",
            f"- 합리적인 가격 {product.price:,}원",
            "- 지금 바로 만나보세요",
        ]
    )


def generate_description(product: Product) -> tuple[str, str]:
    """상품 설명(markdown)과 생성 출처("anthropic" | "fallback")를 반환한다."""
    if not settings.anthropic_api_key:
        return _fallback_description(product), "fallback"
    return _generate_via_anthropic(build_prompt(product)), "anthropic"
