import { describe, expect, it } from "vitest";

import { renderMarkdown } from "../utils/markdown";

describe("renderMarkdown", () => {
  it("마크다운을 HTML 로 변환한다", () => {
    expect(renderMarkdown("**무선 키보드**")).toContain("<strong>무선 키보드</strong>");
  });

  it("불릿 목록을 <ul> 로 변환한다", () => {
    const html = renderMarkdown("- 특징 1\n- 특징 2");
    expect(html).toContain("<ul>");
    expect(html).toContain("<li>특징 1</li>");
  });

  it("raw HTML 을 이스케이프한다 (sanitize 옵션)", () => {
    const html = renderMarkdown('<script>alert("x")</script>안전한 텍스트');
    expect(html).not.toContain("<script>");
    expect(html).toContain("안전한 텍스트");
  });
});
