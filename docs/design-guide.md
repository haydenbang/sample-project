# 디자인 가이드 (Design Guide)

- **프로젝트명**: ShopAdmin 쇼핑몰 백오피스
- **문서 버전**: v1.0
- **담당**: 디자이너(UI/UX)
- **관련 문서**: [애플리케이션 설계서](architecture.md) · [요구사항서](requirements.md)

> 본 문서는 화면 공통의 시각 규칙(색·타이포·간격)과 상태 배지 팔레트를 정의한다.
> 여기의 토큰/톤을 변경하면 `frontend/src/index.css`,
> `frontend/src/components/common/*.css`, `StatusBadge.tsx`(BadgeTone)가 함께
> 영향을 받는다.

---

## 1. 전역 색상 토큰

| 토큰 | 값 | 용도 |
|------|-----|------|
| text-primary | `#212121` | 본문 텍스트 |
| bg-app | `#f5f5f5` | 앱 배경 |
| bg-sidebar | `#1f2933` | 사이드바 배경 |
| accent | `#3b82f6` | 활성 내비게이션·주요 액션 |

## 2. 상태 배지(StatusBadge) 톤 팔레트

톤은 의미 단위로만 추가한다. 상태마다 새 색을 만들지 않는다.

| 톤(BadgeTone) | 배경 | 글자 | 의미 |
|---------------|------|------|------|
| `neutral` | `#eceff1` | `#455a64` | 비활성·초안·보관 |
| `info` | `#e7f0fd` | `#1565c0` | 진행 중(결제·배송) |
| `success` | `#e6f4ea` | `#1e7e34` | 완료·활성·최상위 등급 |
| `warning` | `#fff4e5` | `#b26a00` | 대기·주의 |
| `danger` | `#fdecea` | `#c62828` | 품절·취소 |
| `lowstock` | `#fff3e0` | `#e65100` | 재고 부족 경고 (FR-PRODUCT-06) |

## 3. 상태 코드 → 톤 매핑

`StatusBadge.tsx` 의 `TONE` 상수와 1:1로 유지한다.

| 도메인 | 상태 코드 | 톤 |
|--------|-----------|-----|
| 상품 | DRAFT / ARCHIVED | neutral |
| 상품 | ACTIVE | success |
| 상품 | SOLD_OUT | danger |
| 상품 | LOW_STOCK | lowstock |
| 주문 | PENDING | warning |
| 주문 | PAID / SHIPPED | info |
| 주문 | DELIVERED | success |
| 주문 | CANCELLED | danger |
| 회원 등급 | BRONZE | neutral |
| 회원 등급 | SILVER | info |
| 회원 등급 | GOLD | warning |
| 회원 등급 | VIP | success |

## 4. 타이포그래피 · 간격

| 항목 | 규칙 |
|------|------|
| 서체 | 시스템 폰트 스택 + Noto Sans KR |
| 페이지 제목 | PageHeader 컴포넌트로만 렌더 (h1 직접 사용 금지) |
| 배지 | radius 999px · 12px · 600 weight (`StatusBadge.css`) |
| 콘텐츠 여백 | 24px(상하) × 32px(좌우) — `.app__content` |
| 표 | DataTable 공통 컴포넌트만 사용 — 페이지별 커스텀 표 금지 |
| 카드 | 페이지는 `CardItem`을 직접 쓰지 않고 도메인 카드(`components/cards/`) 파생으로만 사용 |

## 5. 변경 절차 (디자이너 → 개발 파급 경로)

새 톤(색상 의미)을 추가/변경할 때는 아래 순서로 함께 반영한다.

1. 이 문서 §2 팔레트 · §3 매핑 갱신 ← **디자이너**
2. `StatusBadge.tsx` — `BadgeTone` 유니온과 `TONE` 매핑 ← 공통 모듈 개발자
3. `StatusBadge.css` — `.status-badge--{tone}` 클래스 ← 프론트엔드
4. `__tests__/StatusBadge.test.tsx` — 톤 렌더 검증 ← QA

(변경 영향도 데모: scenario/plan-design-change)
