// 상품 목록 페이지.
// 공통 컴포넌트(PageHeader, DataTable, StatusBadge) 와 useProducts 훅을 사용한다.
// AI 상품 설명(FR-AI-01): useAiDescription 훅 + renderMarkdown 으로 표시한다.

import { DataTable, type Column } from "../components/common/DataTable";
import { PageHeader } from "../components/common/PageHeader";
import { StatusBadge } from "../components/common/StatusBadge";
import { useAiDescription } from "../hooks/useAiDescription";
import { useProducts } from "../hooks/useProducts";
import type { Product } from "../types/product";
import { formatKRW } from "../utils/format";
import { renderMarkdown } from "../utils/markdown";

export function ProductsPage() {
  const { products, loading, error } = useProducts();
  const { generate, description, generating, error: aiError } = useAiDescription();

  const columns: Column<Product>[] = [
    { key: "id", header: "ID" },
    { key: "name", header: "상품명" },
    { key: "category", header: "카테고리" },
    { key: "price", header: "단가", render: (p) => formatKRW(p.price) },
    { key: "stock", header: "재고" },
    { key: "status", header: "상태", render: (p) => <StatusBadge status={p.status} /> },
    {
      key: "ai",
      header: "AI 설명",
      render: (p) => (
        <button type="button" onClick={() => generate(p.id)} disabled={generating}>
          {generating ? "생성 중…" : "생성"}
        </button>
      ),
    },
  ];

  return (
    <section>
      <PageHeader title="상품 관리" description="등록된 상품을 조회합니다." />
      {loading && <p>불러오는 중…</p>}
      {error && <p role="alert">{error}</p>}
      {!loading && !error && (
        <DataTable columns={columns} rows={products} rowKey={(p) => p.id} />
      )}
      {aiError && <p role="alert">{aiError}</p>}
      {description && (
        <article aria-label="AI 상품 설명">
          <h3>AI 생성 설명 (상품 #{description.product_id})</h3>
          {/* renderMarkdown 은 sanitize 옵션으로 raw HTML 을 이스케이프한다 */}
          <div dangerouslySetInnerHTML={{ __html: renderMarkdown(description.description_md) }} />
        </article>
      )}
    </section>
  );
}
