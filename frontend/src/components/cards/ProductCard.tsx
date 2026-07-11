// 상품 카드 — 공통 CardItem 을 상품 도메인으로 확장한 파생 컴포넌트.
// CardItem 의 props 계약이 바뀌면 이 컴포넌트와 사용 페이지가 함께 영향받는다.

import { CardItem } from "../common/CardItem";
import { StatusBadge } from "../common/StatusBadge";
import type { Product } from "../../types/product";
import { formatKRW } from "../../utils/format";

export function ProductCard({ product }: { product: Product }) {
  return (
    <CardItem
      title={product.name}
      subtitle={product.category}
      badge={<StatusBadge status={product.status} />}
      footer={
        <span>
          {formatKRW(product.price)} · 재고 {product.stock}
        </span>
      }
    />
  );
}
