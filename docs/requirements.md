# 기능 요구사항서 (Functional Requirements Specification)

- **프로젝트명**: ShopAdmin — 쇼핑몰 백오피스(Back-office) 샘플 프로젝트
- **문서 버전**: v1.0
- **최종 수정일**: 2026-06-21
- **목적**: 본 문서는 `change-propagator` 앱이 변경 영향도 분석 데모에 활용하는 샘플 프로젝트의 기능 요구사항을 정의한다.

---

## 1. 개요

ShopAdmin은 쇼핑몰 운영자가 **상품 / 주문 / 회원**을 관리하는 SPA(Single Page Application) 백오피스다.
프론트엔드(React)와 백엔드(FastAPI)로 구성되며, REST API로 통신한다.

### 1.1 시스템 구성

| 영역 | 기술 스택 |
|------|-----------|
| Frontend | Vite + React + TypeScript |
| Backend | FastAPI + SQLAlchemy (Python) |
| LLM | Anthropic SDK (AI 상품 설명 생성) |
| DB | SQLite(개발) / PostgreSQL(운영 가정) |
| 배포 | Docker, docker-compose |
| CI/CD | GitHub Actions |

### 1.2 사용자 역할 (Role)

| 역할 | 설명 | 권한 |
|------|------|------|
| `ADMIN` | 최고 관리자 | 모든 기능 |
| `STAFF` | 운영 담당자 | 상품/주문 조회·수정, 회원 조회 |
| `VIEWER` | 조회 전용 | 모든 조회만 가능 |

---

## 2. 기능 요구사항

### FR-AUTH: 인증/인가

| ID | 요구사항 | 우선순위 |
|----|----------|----------|
| FR-AUTH-01 | 사용자는 이메일/비밀번호로 로그인하고 JWT 액세스 토큰을 발급받는다. | High |
| FR-AUTH-02 | 보호된 API는 `Authorization: Bearer <token>` 헤더를 검증한다. | High |
| FR-AUTH-03 | 토큰에는 사용자 식별자와 역할(role)이 포함된다. | High |
| FR-AUTH-04 | 역할 기반으로 쓰기 작업(생성/수정/삭제) 접근을 제어한다. | Medium |

### FR-PRODUCT: 상품 관리

| ID | 요구사항 | 우선순위 |
|----|----------|----------|
| FR-PRODUCT-01 | 상품 목록을 페이지네이션으로 조회한다. | High |
| FR-PRODUCT-02 | 상품을 등록/수정/삭제한다. | High |
| FR-PRODUCT-03 | 상품은 `DRAFT / ACTIVE / SOLD_OUT / ARCHIVED` 상태를 가진다. | High |
| FR-PRODUCT-04 | 재고(`stock`)가 0이면 상태가 자동으로 `SOLD_OUT`이 된다. | Medium |
| FR-PRODUCT-05 | 카테고리별로 상품을 필터링한다. | Low |
| FR-PRODUCT-06 | 재고가 임계치(기본 5개) 이하이면 "재고 부족" 알림을 표시한다. **(신규)** | High |
| FR-PRODUCT-07 | 운영자는 상품별 재고 임계치를 설정할 수 있다. **(신규)** | Medium |

> **[변경 영향 - 미구현]** FR-PRODUCT-06/07 은 요구사항과 디자인(lowstock 배지 톤)만 준비된 상태이며 아직 구현되지 않았다.
> 구현 시 영향 예상 범위:
> - DB: `products.low_stock_threshold` 컬럼 추가 (db-schema.md, models/product.py)
> - Backend: 재고 부족 판정 로직 및 응답 필드 추가 (schemas/product.py, routers/products.py)
> - Frontend: `ProductsPage` 에 재고 부족 배지 표시 (StatusBadge `LOW_STOCK` 톤 활용)

### FR-AI: AI 지원 기능

| ID | 요구사항 | 우선순위 |
|----|----------|----------|
| FR-AI-01 | 상품 정보를 기반으로 AI(LLM)가 상품 소개 문구(마크다운)를 생성한다. API 키 미설정 시 오프라인 템플릿으로 대체한다. | Low |
| FR-AI-02 | 운영자가 화면 사용법·할인 정책을 AI 챗(운영 도우미)으로 질의할 수 있다. 대화 이력 기반 멀티턴을 지원하며 API 키 미설정 시 규칙 기반 응답으로 대체한다. | Low |

### FR-ORDER: 주문 관리

| ID | 요구사항 | 우선순위 |
|----|----------|----------|
| FR-ORDER-01 | 주문 목록을 상태별로 조회한다. | High |
| FR-ORDER-02 | 주문은 `PENDING / PAID / SHIPPED / DELIVERED / CANCELLED` 상태를 가진다. | High |
| FR-ORDER-03 | 주문 생성 시 상품 단가·수량으로 합계를 계산한다. | High |
| FR-ORDER-04 | 할인 정책(쿠폰/등급)에 따라 최종 결제 금액을 산출한다. | High |
| FR-ORDER-05 | 주문 상태 전이는 정해진 순서를 따른다(역행 불가). | Medium |

### FR-USER: 회원 관리

| ID | 요구사항 | 우선순위 |
|----|----------|----------|
| FR-USER-01 | 회원 목록을 조회한다. | High |
| FR-USER-02 | 회원 등급(`BRONZE / SILVER / GOLD / VIP`)을 관리한다. | Medium |
| FR-USER-03 | 회원 등급에 따라 주문 할인율이 달라진다. | Medium |

### FR-DASH: 대시보드(공통)

| ID | 요구사항 | 우선순위 |
|----|----------|----------|
| FR-DASH-01 | 모든 목록 화면은 공통 컴포넌트(`PageHeader`, `DataTable`, `StatusBadge`)를 사용한다. | High |
| FR-DASH-02 | 상태 값은 `StatusBadge` 공통 컴포넌트로 일관되게 표시한다. | Medium |
| FR-DASH-03 | 대시보드는 공통 `CardItem` 파생 도메인 카드(`ProductCard`·`UserCard`)로 최근 상품/회원을 요약 표시한다. | Medium |

---

## 3. 할인 정책 (비즈니스 규칙)

최종 결제 금액 = `상품 합계 - 등급 할인 - 쿠폰 할인` (음수 방지, 0 하한)

| 회원 등급 | 등급 할인율 |
|-----------|-------------|
| BRONZE | 0% |
| SILVER | 3% |
| GOLD | 5% |
| VIP | 10% |

> 쿠폰 할인은 정액(`AMOUNT`) 또는 정률(`PERCENT`) 중 하나로 적용한다.

---

## 4. 비기능 요구사항

| ID | 요구사항 |
|----|----------|
| NFR-01 | 백엔드/프론트엔드는 각각 단위 테스트를 보유한다. |
| NFR-02 | Docker 이미지로 빌드/배포 가능해야 한다. |
| NFR-03 | 환경 변수(`.env`)로 DB 접속/시크릿/CORS 설정을 주입한다. |
| NFR-04 | CI 파이프라인에서 lint/test/build가 자동 실행된다. |

---

## 5. 변경 영향도 데모 시나리오 매핑

본 프로젝트는 데모 1편당 브랜치 1개, 총 5종의 변경 시나리오 브랜치를 제공한다. 각 시나리오는 의도적으로 "영향 받는 다른 파일이 미반영된" 상태를 포함한다.

| 데모 | 시나리오 브랜치 | 발원 역할 | 변경 트리거 | 영향 받는 영역 |
|------|-----------------|-----------|-------------|----------------|
| ① | `scenario/plan-design-change` | PM/기획 + 디자이너 | 재고 부족 알림 요구사항(FR-PRODUCT-06/07) + lowstock 배지 톤 신설 | 미구현 백엔드(모델·라우터)·프론트(페이지·훅), StatusBadge 테스트 |
| ② | `scenario/membership-api-revamp` | 백엔드 | 멤버십 개편 — 등급 Enum 추가 + 주문 응답 스펙 변경(total→final_amount) | 할인 서비스·테스트, 프론트 user/order 타입·zod·페이지, API/DB 문서 |
| ③ | `scenario/common-card-refactor` | 공통 개발자 | 기반 공통 컴포넌트(CardItem) props 계약 개편 | 파생 카드(ProductCard·UserCard)→대시보드 연쇄, 테스트 |
| ④ | `scenario/dependency-upgrade` | 보안 + 백엔드 | 의존성 동시 상향 — marked 보안 패치(CVE) + anthropic SDK 일반 메이저 버전업 | FE markdown 유틸·테스트·페이지, BE LLM 서비스 2곳·테스트 |
| ⑤ | `scenario/devops-port-standardize` | DevOps | 앱 서버 포트/헬스체크 설정 도입 | helm, Dockerfile, compose, CI |

각 시나리오의 변경/전파 정답 라벨은 [docs/eval-scenarios.json](eval-scenarios.json) 참고.
