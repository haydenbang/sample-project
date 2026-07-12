# 애플리케이션 설계서 (Application Architecture Specification)

- **프로젝트명**: ShopAdmin 쇼핑몰 백오피스
- **문서 버전**: v1.0
- **담당**: 애플리케이션 설계자
- **관련 문서**: [요구사항서](requirements.md) · [API 명세서](api-spec.md) · [DB 스키마](db-schema.md) · [디자인 가이드](design-guide.md)

> 본 문서는 시스템 구성과 레이어 책임, 모듈 간 의존 방향을 정의한다.
> 레이어 경계나 모듈 책임이 바뀌면 백엔드/프론트엔드 코드 구조와
> 배포 구성(deploy/, ci/)이 함께 영향을 받는다.

---

## 1. 시스템 컨텍스트

```
[Browser SPA (React)] ──HTTP/JSON──> [FastAPI Backend] ──ORM──> [SQLite/PostgreSQL]
                                          │
                                          └──HTTPS──> [Anthropic LLM API]
                                                      (AI 상품 설명 · 운영 도우미 챗)
```

- 프론트엔드는 Vite 기반 React SPA로, 모든 데이터는 REST API로만 접근한다.
- 백엔드는 FastAPI 단일 서비스이며 LLM 호출은 백엔드에서만 수행한다
  (API 키를 브라우저에 노출하지 않는다).
- 개발은 SQLite, 운영은 PostgreSQL을 가정한다(docs/db-schema.md).

## 2. 백엔드 레이어드 아키텍처

의존 방향은 항상 위→아래 단방향이다. 역방향 import는 금지한다.

| 레이어 | 위치 | 책임 | 규칙 |
|--------|------|------|------|
| Router | `app/routers/` | HTTP 계약(경로·상태코드·권한), 요청/응답 스키마 바인딩 | 비즈니스 로직 금지 — 서비스에 위임 |
| Service | `app/services/` | 비즈니스 규칙(할인 정책, AI 생성, 도우미 챗) | DB 세션은 인자로 받는다 |
| Schema | `app/schemas/` | Pydantic 요청/응답 계약 — API 명세서와 1:1 | 모델(ORM)을 직접 노출하지 않는다 |
| Model | `app/models/` | SQLAlchemy ORM — DB 스키마 정의서와 1:1 | enum 등 도메인 값의 단일 출처 |
| Common | `app/common/` | 인증(JWT)·권한(require_roles)·보안 유틸 | 모든 레이어에서 사용 가능 |
| Config | `app/config.py` | 환경 변수 주입의 단일 지점 | 새 env 키는 Dockerfile/compose/CI/.env.example 동반 수정 |

## 3. 프론트엔드 구조

```
pages/*  ──uses──>  hooks/*  ──calls──>  api/client.ts  ──HTTP──>  backend
   │
   └─renders─>  components/common/*  (DataTable · PageHeader · StatusBadge)
                types/*  ·  validation/*.schema.ts (zod)
```

| 구역 | 책임 | 동기화 대상 |
|------|------|-------------|
| `pages/` | 화면 단위 조립 — 데이터는 훅에서만 받는다 | — |
| `hooks/` | TanStack Query 서버 상태(조회·뮤테이션) | api/client.ts |
| `api/client.ts` | 엔드포인트 계약의 단일 지점 | docs/api-spec.md |
| `types/` | 응답 타입 — 백엔드 schemas와 1:1 | backend/app/schemas/ |
| `validation/` | zod 런타임 검증 스키마 | types/ 와 동일 형태 유지 |
| `components/common/` | 전 페이지 공용 기반 컴포넌트 — props 변경은 파생·사용처 전체 파급 | docs/design-guide.md |
| `components/cards/` | 도메인 카드 — 공통 `CardItem` 파생(조합) 계층 | components/common/CardItem |

## 4. 대표 데이터 흐름 — 주문 목록 조회

```
OrdersPage → useOrders() → api.getOrders()
  → GET /api/orders (routers/orders.py, require_roles)
  → order_service.list_orders(db) → models/order.py
  ← schemas/order.OrderListOut ← zod 검증(validation/order.schema.ts) ← 화면 렌더
```

## 4a. 주변 서비스 — 포인트 적립 (Java/Spring)

```
[point-service (Spring Boot, :8081)] ──REST──> [FastAPI Backend]
  controller/PointController → service/PointCalculator (등급별 적립률)
  client/ShopAdminClient → GET /api/orders · /api/users/{id}
  domain/UserGrade · dto/OrderSummaryDto = ShopAdmin API 계약의 미러
```

- 포인트 적립은 별도 팀이 Java(Spring Boot)로 운영하는 주변 서비스다
  (`backend-java/`). SI 폴리글랏 구성 — 본체(Python)와 REST 계약으로만 결합한다.
- **계약 동기화 규칙**: `UserGrade` enum과 주문 응답 필드(`total` 등)가 본체에서
  바뀌면 `domain/UserGrade.java`·`dto/OrderSummaryDto.java`·`service/PointCalculator.java`
  가 함께 갱신 대상이 된다.

## 5. 배포 토폴로지

| 구성 | 위치 | 내용 |
|------|------|------|
| 컨테이너 | `backend/Dockerfile` · `backend-java/Dockerfile` · `frontend/Dockerfile`(nginx) | 서비스별 이미지 |
| 로컬 통합 | `docker-compose.yml` | backend + point-service + frontend 동시 기동 |
| 운영 배포 | `deploy/helm/shopadmin/` | Deployment/Service/values — 포트·env 주입 |
| CI | `ci/ci.yml` | 백엔드 pytest → 프론트 tsc/vitest → 이미지 빌드 |
| 스크립트 | `scripts/deploy.sh` | 이미지 태깅·helm upgrade |

> 포트/환경변수 규약이 바뀌면 위 구성과 `backend-java/src/main/resources/application.yml`
> 이 함께 영향을 받는다. (변경 영향도 데모: scenario/devops-port-standardize)

## 6. 설계 결정 기록 (요약)

- **LLM 호출은 서비스 레이어 전용** — 라우터/프론트에서 직접 호출 금지.
  키 미설정 시 오프라인 폴백으로 동작해 데모·CI가 외부 의존 없이 돈다.
- **enum의 단일 출처는 models/** — schemas·프론트 types·StatusBadge 매핑은
  models 의 enum을 따라간다(docs/db-schema.md §4).
- **공통 컴포넌트 계약 변경은 breaking** — StatusBadge 등의 props 변경은
  전 페이지 회귀 확인이 필요하다(docs/design-guide.md §5).
