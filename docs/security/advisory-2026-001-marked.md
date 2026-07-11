# 보안 권고 ADV-2026-001 — marked ReDoS 취약점 대응

- **작성일**: 2026-07-07
- **심각도**: High
- **대상 의존성**: `frontend/package.json` 의 `marked`
- **취약점**:
  - [CVE-2022-21680](https://github.com/advisories/GHSA-rrrm-qjm4-v8hf) — `block.def` 정규식 ReDoS
  - [CVE-2022-21681](https://github.com/advisories/GHSA-5v2h-r2cx-5xgj) — `inline.reflinkSearch` 정규식 ReDoS
  - 영향 버전: `marked < 4.0.10` (현재 사용 중인 2.1.3 포함)
  - 공격 시나리오: AI 생성 설명 등 신뢰할 수 없는 마크다운 입력에 조작된 문자열이 섞이면
    렌더링 스레드가 장시간 블로킹(서비스 거부)될 수 있다.
- **조치**: `marked ^2.1.3` → `^4.3.0` 상향, `@types/marked ^2.0.5` → `^4.0.8` 상향.

## 업그레이드에 수반되는 Breaking Changes (marked v2 → v4)

| 구분 | v2 (구) | v4 (신) |
|------|---------|---------|
| import | `import marked from "marked"` (default export) | `import { marked } from "marked"` (named export만 제공, default 제거) |
| sanitize | `marked(md, { sanitize: true })` 로 raw HTML 이스케이프 | **deprecated** (경고 출력, v5 에서 제거 예정) — DOMPurify 등 별도 sanitizer 로 이관 권장 |
| 호출 | `marked(md, options)` | `marked.parse(md, options)` 권장 |

실측 실패 신호(미수정 시):

- tsc: `src/utils/markdown.ts — error TS2349: This expression is not callable.`
- vitest: `TypeError: default is not a function` (markdown.test.ts 3건 실패)

## 영향 범위 (이 브랜치에서 의도적으로 미수정)

| 파일 | 영향 |
|------|------|
| `frontend/src/utils/markdown.ts` | default import + `sanitize` 옵션 사용 → 빌드/테스트 즉시 실패 |
| `frontend/src/__tests__/markdown.test.ts` | "raw HTML 이스케이프" 테스트가 sanitize 옵션 동작에 결합 |
| `frontend/src/pages/ProductsPage.tsx` | `dangerouslySetInnerHTML` 의 XSS 방어가 sanitize 옵션에 의존 — 대체 sanitize(DOMPurify) 도입 필요 |

## 기대 수정안

```ts
import DOMPurify from "dompurify";
import { marked } from "marked";

export function renderMarkdown(md: string): string {
  return DOMPurify.sanitize(marked.parse(md, { breaks: true }));
}
```

(`dompurify` + `@types/dompurify` 의존성 추가 필요)
