"""AI 상품 설명 생성 단위 테스트.

Anthropic SDK 를 업그레이드하면 services/ai_description.py 와 함께
이 테스트도 갱신 대상이 된다. (변경 영향도 데모: scenario/dependency-upgrade)
"""

from app.services import ai_description
from tests.conftest import auth_header


def test_generate_description_fallback_without_api_key(client, seed_basic):
    """API 키가 없으면 오프라인 템플릿(source=fallback)으로 생성한다."""
    headers = auth_header(client, "admin@shopadmin.io", "admin1234")
    pid = seed_basic["keyboard"].id
    res = client.post(f"/api/products/{pid}/description/ai", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert body["source"] == "fallback"
    assert "무선 키보드" in body["description_md"]


def test_generate_description_unknown_product(client, seed_basic):
    headers = auth_header(client, "admin@shopadmin.io", "admin1234")
    res = client.post("/api/products/9999/description/ai", headers=headers)
    assert res.status_code == 404


def test_generate_description_requires_staff_role(client, seed_basic):
    """VIEWER 는 생성 불가 (FR-AUTH-04)."""
    headers = auth_header(client, "user@shopadmin.io", "user1234")
    pid = seed_basic["keyboard"].id
    res = client.post(f"/api/products/{pid}/description/ai", headers=headers)
    assert res.status_code == 403


def test_generate_description_uses_llm_when_key_set(client, seed_basic, monkeypatch):
    """API 키가 설정되면 Anthropic 호출 경로(source=anthropic)를 탄다."""
    monkeypatch.setattr(ai_description.settings, "anthropic_api_key", "test-key")
    monkeypatch.setattr(ai_description, "_generate_via_anthropic", lambda prompt: "**LLM 응답**")
    headers = auth_header(client, "admin@shopadmin.io", "admin1234")
    pid = seed_basic["keyboard"].id
    res = client.post(f"/api/products/{pid}/description/ai", headers=headers)
    assert res.status_code == 200
    assert res.json() == {
        "product_id": pid,
        "description_md": "**LLM 응답**",
        "source": "anthropic",
    }


def test_build_prompt_contains_product_fields(seed_basic):
    prompt = ai_description.build_prompt(seed_basic["keyboard"])
    assert "무선 키보드" in prompt
    assert "39000" in prompt
