# 업그레이드 노트 — anthropic Python SDK 0.3.11 → 0.40.0

- **작성일**: 2026-07-11
- **동기**: 보안 이슈가 아닌 **일반 메이저 버전업** — 구 SDK(0.3.x)는 유지보수 종료
  세대이며, 최신 모델은 Messages API 로만 제공된다.
- **대상 의존성**: `backend/requirements.txt` 의 `anthropic`

## Breaking Changes (0.3.x → 0.40.x)

| 구분 | 0.3.x (구) | 0.40.x (신) |
|------|------------|-------------|
| 엔드포인트 | `client.completions.create(...)` | `client.messages.create(...)` |
| 프롬프트 | `HUMAN_PROMPT`/`AI_PROMPT` 문자열 이어붙이기 | `messages=[{"role","content"}]` 배열 + `system` 파라미터 |
| 토큰 상한 | `max_tokens_to_sample` | `max_tokens` |
| 모델 | `claude-2` (retired) | 최신 모델 id (예: `claude-sonnet-4-6`) |
| 응답 | `completion.completion` (str) | `message.content[0].text` |

## 영향 범위 (이 브랜치에서 의도적으로 미수정)

| 파일 | 영향 |
|------|------|
| `backend/app/services/ai_description.py` | completions API·HUMAN_PROMPT·`claude-2`·`max_tokens_to_sample` 전부 legacy — 호출 즉시 실패 |
| `backend/app/services/assistant_chat.py` | `build_prompt` 의 멀티턴 이어붙이기 방식 전체가 legacy — Messages 배열 전환 필요 |
| `backend/tests/test_ai_description.py` | 서비스 표면 변경에 따른 테스트 갱신 대상 |
| `backend/tests/test_assistant.py` | 폴백 경로는 유지되나 LLM 경로 계약 변경 확인 필요 |

## 기대 수정안 (요약)

```python
client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
message = client.messages.create(
    model=LLM_MODEL,
    max_tokens=MAX_TOKENS,
    system=SYSTEM_CONTEXT,
    messages=[{"role": m.role, "content": m.content} for m in messages],
)
return message.content[0].text.strip()
```
