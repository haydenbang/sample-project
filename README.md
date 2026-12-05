# ShopAdmin — 변경 영향도 분석 데모용 샘플 프로젝트

**change-analyzer 데모의 분석 대상** 프로젝트입니다. React SPA(프론트엔드) +
FastAPI(백엔드) 백오피스로 상품/주문/회원을 관리하며, LLM 기능(AI 상품 설명·운영
도우미 챗)과 배포 구성(Docker/helm/CI)을 포함합니다. 포인트 적립은 별도 팀이
운영하는 **Java/Spring Boot 주변 서비스**(`backend-java/`)로, 본체와 REST 계약으로
결합하는 SI 폴리글랏 구성을 재현합니다.

## 데모 시나리오 (브랜치 5종)

각 브랜치는 `main` 과 비교해 "변경은 했지만 영향 지점이 미반영된" 상태를 담고
있습니다. change-analyzer 에서 **base=`main`, head=시나리오 브랜치**를 선택해
분석합니다. 정답 라벨: [docs/eval-scenarios.json](docs/eval-scenarios.json)

| 데모 | 브랜치 | 발원 | 스토리 |
|------|--------|------|--------|
| ① | `scenario/plan-design-change` | 기획+디자이너 | 재고 부족 알림 요구사항 + lowstock 배지 톤 — 개발 미착수 |
| ② | `scenario/membership-api-revamp` | 백엔드 | PLATINUM 등급 신설 + 주문 응답 스펙 변경(total→final_amount) — Java 포인트 서비스까지 전파 |
| ③ | `scenario/common-card-refactor` | 공통 개발자 | 기반 CardItem 계약 개편 → 파생 카드→페이지 연쇄 |
| ④ | `scenario/dependency-upgrade` | 보안+백엔드 | marked 보안 패치(CVE) + anthropic SDK 메이저 버전업 + jackson-databind 보안 패치(Maven) |
| ⑤ | `scenario/devops-port-standardize` | DevOps | 포트/헬스체크 표준화 → helm·Docker·compose·CI·Java application.yml 전파 |

## 구성 · 문서

```
backend/       FastAPI (models/schemas/routers/services) + pytest
backend-java/  Spring Boot 포인트 적립 서비스 (Maven) — UserGrade·주문 계약 미러 + JUnit
frontend/      Vite+React+TS — components/common(기반)·cards(파생)·pages·hooks·validation + vitest
docs/          requirements · db-schema · api-spec · architecture · design-guide · eval-scenarios.json
deploy/ ci/ docker-compose.yml   helm 차트·CI 정의·컨테이너 구성
```

## 로컬 실행

```bash
# 백엔드 — http://localhost:8000/docs
cd backend && python -m venv .venv && .venv\Scripts\activate
pip install -r requirements-dev.txt && uvicorn app.main:app --reload

# 프론트엔드 — http://localhost:5173
cd frontend && npm install && npm run dev
```

기본 계정: `admin@shopadmin.io / admin1234` (ADMIN) · 테스트: `pytest` / `npm run test`


## Team Conventions & Reference Guidelines

Apply the conventions below ONLY where relevant to this change. Do not invent rules beyond these excerpts; ignore unrelated ones.

[1] team-code-rules › 2. 타입 힌트 (필수)
- 모든 함수 시그니처(인자·반환값)에 타입 힌트를 반드시 명시한다. Any 사용을 금지한다.
- 선택 값은 Optional[X] 대신 X | None 표기를 사용한다.

[2] team-code-rules › 3. 레이어드 아키텍처 (중요)
- 의존 방향은 router → service → model/schema 단방향만 허용한다. 역방향 import를 금지한다.
- 라우터(controller)에는 HTTP 계약(경로·상태코드·권한·스키마 바인딩)만 두고, 비즈니스 로직은 반드시 service 레이어에 구현한다.
- service는 DB 세션을 인자로 받는다(전역 세션·라우터에서 직접 쿼리 금지).
- ORM 모델을 API 응답으로 직접 반환하지 않는다 — 반드시 Pydantic 스키마를 경유한다.

[3] team-code-rules › 7. enum 분기 처리 (중요)
- enum 값별 분기는 if/elif 체인 대신 dict 매핑 상수 를 사용한다.
- 미정의 enum 값의 조용한 폴백을 금지한다. dict.get(key, 기본값) 형태로 미정의 등급을 0이나 기본값으로 흘려보내면, 새 enum 값이 추가될 때 매핑 누락이 소리 없이 잘못된 결과를 만든다.
- 매핑에 없는 enum 값은 ValueError(f"지원하지 않는 등급: {값}") 형식의 한국어 메시지로 즉시 실패시킨다.
python int:
 if grade not in GRADE_DISCOUNT_RATE:
 raise ValueError(f"지원하지 않는 등급: {grade}")
 return int(subtotal * GRADE_DISCOUNT_RATE[grade])]]>