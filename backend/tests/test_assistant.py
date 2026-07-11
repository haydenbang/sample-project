"""운영 도우미 챗 API 테스트 (FR-AI-02) — 오프라인 폴백 경로."""

from tests.conftest import auth_header


def _chat(client, headers, content: str):
    return client.post(
        "/api/assistant/chat",
        json={"messages": [{"role": "user", "content": content}]},
        headers=headers,
    )


def test_chat_requires_auth(client, seed_basic):
    res = client.post(
        "/api/assistant/chat",
        json={"messages": [{"role": "user", "content": "안녕"}]},
    )
    assert res.status_code in (401, 403)


def test_chat_fallback_reply(client, seed_basic):
    headers = auth_header(client, "admin@shopadmin.io", "admin1234")
    res = _chat(client, headers, "할인 정책 알려줘")
    assert res.status_code == 200
    body = res.json()
    assert body["source"] == "fallback"  # 테스트 환경은 API 키 미설정
    assert "할인" in body["reply"]


def test_chat_rejects_empty_messages(client, seed_basic):
    headers = auth_header(client, "admin@shopadmin.io", "admin1234")
    res = client.post("/api/assistant/chat", json={"messages": []}, headers=headers)
    assert res.status_code == 422
