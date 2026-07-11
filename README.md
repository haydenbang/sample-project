# ShopAdmin — 변경 영향도 분석 데모용 샘플 프로젝트

**change-analyzer 데모의 분석 대상** 프로젝트입니다. React SPA(프론트엔드) +
FastAPI(백엔드) 백오피스로 상품/주문/회원을 관리하며, LLM 기능(AI 상품 설명·운영
도우미 챗)과 배포 구성(Docker/helm/CI)을 포함합니다.

## 데모 시나리오 (브랜치 5종)

각 브랜치는 `main` 과 비교해 "변경은 했지만 영향 지점이 미반영된" 상태를 담고
있습니다. change-analyzer 에서 **base=`main`, head=시나리오 브랜치**를 선택해
분석합니다. 정답 라벨: [docs/eval-scenarios.json](docs/eval-scenarios.json)

| 데모 | 브랜치 | 발원 | 스토리 |
|------|--------|------|--------|
| ① | `scenario/plan-design-change` | 기획+디자이너 | 재고 부족 알림 요구사항 + lowstock 배지 톤 — 개발 미착수 |
| ② | `scenario/membership-api-revamp` | 백엔드 | PLATINUM 등급 신설 + 주문 응답 스펙 변경(total→final_amount) |
| ③ | `scenario/common-card-refactor` | 공통 개발자 | 기반 CardItem 계약 개편 → 파생 카드→페이지 연쇄 |
| ④ | `scenario/dependency-upgrade` | 보안+백엔드 | marked 보안 패치(CVE) + anthropic SDK 메이저 버전업 |
| ⑤ | `scenario/devops-port-standardize` | DevOps | 포트/헬스체크 표준화 → helm·Docker·compose·CI 전파 |

## 구성 · 문서

```
backend/   FastAPI (models/schemas/routers/services) + pytest
frontend/  Vite+React+TS — components/common(기반)·cards(파생)·pages·hooks·validation + vitest
docs/      requirements · db-schema · api-spec · architecture · design-guide · eval-scenarios.json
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

[1] team-code-rules › 2. 표시 라벨·색상 매핑 (중요)
- enum/유니온 값의 화면 표시 문자열은 JSX 안에 하드코딩하거나 삼항 연산자로 분기하지 않는다.
- <도메인>_LABELS 이름의 Record<타입, string> 상수로 정의하고 컴포넌트에서는 조회만 한다.
색상도 동일하게 <도메인>_COLORS 로 관리한다.
 typescript = {
 BRONZE: "브론즈",
 SILVER: "실버",
 GOLD: "골드",
 PLATINUM: "플래티넘",
 VIP: "VIP",
};]]>

[2] team-code-rules › 4. enum 분기 처리 (중요)
- enum 값별 분기는 if/elif 체인 대신 dict 매핑 상수 를 사용한다.
- 미정의 enum 값의 조용한 폴백을 금지한다. dict.get(key, 기본값) 형태로 미정의 등급을
0이나 기본값으로 흘려보내면, 새 enum 값이 추가될 때 매핑 누락이 소리 없이 잘못된 결과를 만든다.
 - 매핑에 없는 enum 값은 ValueError(f"지원하지 않는 등급: {값}") 형식의 한국어 메시지로 즉시 실패 시킨다.
python

[3] team-code-rules › 2. 타입 힌트
- 모든 함수 시그니처(인자·반환값)에 타입 힌트를 명시한다.

[4] team-code-rules › 6. 테스트
- enum 기반 정책(등급별 할인율 등) 테스트는 개별 값 나열 대신
@pytest.mark.parametrize 로 전체 enum 값을 순회 하도록 작성한다.
 새 값이 추가되면 테스트가 자동으로 누락을 잡아내게 하기 위함이다.

[5] team-code-rules › 목적과 적용 범위
우리 팀 Python 백엔드(FastAPI·SQLAlchemy·Pydantic) 코드에 적용하는 공통 규칙이다.
 코드 리뷰와 자동 생성 코드 모두 이 규칙을 따라야 한다.

[6] team-code-rules › 목적과 적용 범위
우리 팀 React + TypeScript 프론트엔드 코드에 적용하는 공통 규칙이다.
 코드 리뷰와 자동 생성 코드 모두 이 규칙을 따라야 한다.