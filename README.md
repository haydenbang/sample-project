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
