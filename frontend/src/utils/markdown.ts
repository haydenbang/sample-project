// 마크다운 → HTML 변환 유틸. AI 상품 설명(FR-AI-01) 렌더링에 사용한다.
//
// marked v2 API(default export + sanitize 옵션)를 사용한다.
// marked 를 v4+ 로 올리면 default export 와 sanitize/sanitizer 옵션이 제거되어
// 이 파일과 사용처(ProductsPage), 테스트가 함께 영향받는다.
// (변경 영향도 데모: scenario/frontend-security-upgrade)

import marked from "marked";

export function renderMarkdown(md: string): string {
  // sanitize: true — 입력에 섞인 raw HTML 을 이스케이프한다 (v4 에서 옵션 제거됨)
  return marked(md, { sanitize: true, breaks: true });
}
