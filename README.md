# ShopAdmin — 쇼핑몰 백오피스 샘플 프로젝트

`change-propagator` 앱의 **변경 영향도 분석 데모**를 위한 타깃 샘플 프로젝트입니다.
React(프론트엔드) + FastAPI(백엔드)로 구성된 SPA 백오피스로, 상품/주문/회원을 관리합니다.

## 구성

```
sample-project/
├── docs/                  # 요구사항서·DB스키마·API명세·시나리오 문서
├── backend/               # FastAPI + SQLAlchemy + pytest
│   ├── app/
│   │   ├── models/ schemas/ routers/ services/ common/
│   │   ├── config.py      # 환경 변수 주입 지점
│   │   └── main.py
│   ├── tests/
│   ├── Dockerfile
│   └── requirements*.txt
├── frontend/              # Vite + React + TS + vitest
│   ├── src/
│   │   ├── components/common/  # StatusBadge·PageHeader·DataTable·CardItem (공통 기반)
│   │   ├── components/cards/   # ProductCard·UserCard (CardItem 파생 도메인 카드)
│   │   ├── pages/ hooks/ types/ api/ utils/ validation/
│   │   └── __tests__/
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
├── scripts/deploy.sh
└── ci/ci.yml             # 샘플 CI/CD 파이프라인 정의 (데모용, 실행되지는 않음)
```

## 문서

| 문서 | 설명 |
|------|------|
| [기능 요구사항서](docs/requirements.md) | 기능/비기능 요구사항 |
| [DB 스키마 정의서](docs/db-schema.md) | 테이블·컬럼·Enum 정의 |
| [API 명세서](docs/api-spec.md) | REST 엔드포인트 계약 |
| [애플리케이션 설계서](docs/architecture.md) | 시스템 구성·레이어 책임·배포 토폴로지 |
| [디자인 가이드](docs/design-guide.md) | 색상 토큰·배지 톤 팔레트·변경 절차 |
| [평가 시나리오 정답지](docs/eval-scenarios.json) | 데모 브랜치별 변경/전파 정답 라벨 |

## 로컬 실행

### 백엔드
```bash
cd backend
python -m venv .venv && source .venv/Scripts/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload          # http://localhost:8000/docs
pytest                                  # 단위 테스트
```

기본 계정: `admin@shopadmin.io / admin1234` (ADMIN), `user@shopadmin.io / user1234` (VIEWER)

### 프론트엔드
```bash
cd frontend
npm install
npm run dev                             # http://localhost:5173
npm run test                            # 단위 테스트
```

### Docker
```bash
docker compose up --build               # frontend :8080 / backend :8000
```

## 변경 영향도 데모 시나리오

이 저장소는 change-analyzer 데모 전용 예시 프로젝트입니다. 각 시나리오는 별도
브랜치로 제공되며 `main` 과의 diff 로 영향 범위를 비교합니다. 변경 주체·전파
정답 라벨은 [docs/eval-scenarios.json](docs/eval-scenarios.json) 참고.

| 브랜치 | 변경 주체 | 변경 트리거 | 영향 |
|--------|-----------|-------------|------|
| `scenario/stats-endpoint-add` | 기획(PM) | 응답 필드 `sales_count` 추가 | router→FE 타입/훅/페이지 |
| `scenario/membership-tier` | 백엔드 | PLATINUM 등급 신설(enum) | 할인 매핑 누락(CRITICAL)→FE 타입 |
| `scenario/api-spec-change` | 설계자+백엔드 | `/api/orders` 응답 `total`→`final_amount` | FE client/hooks/page/zod |
| `scenario/discount-policy-change` | 백엔드 | 할인 서비스 시그니처·정책 변경 | order_service→tests→FE 표시 |
| `scenario/domain-mapping-brand` | 설계자 | 신규 brands 도메인+FK 매핑 | schema/router/seed→FE 전반 |
| `scenario/req-change` | PM(고객 요구) | 요구사항서에 재고 알림 요구 추가 | 미구현 코드 지점 추적 |
| `scenario/shared-component-change` | 공통 모듈(FE) | `StatusBadge` props 계약 변경 | 사용하는 전 페이지·테스트 |
| `scenario/devops-port-standardize` | DevOps | 서버 포트/헬스체크 표준화 설정 도입 | helm/Dockerfile/compose/CI |
