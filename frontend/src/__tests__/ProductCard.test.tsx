import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ProductCard } from "../components/cards/ProductCard";
import type { Product } from "../types/product";

const product: Product = {
  id: 1,
  name: "무선 키보드",
  category: "주변기기",
  price: 39000,
  stock: 12,
  status: "ACTIVE",
};

describe("ProductCard (CardItem 파생)", () => {
  it("상품명·카테고리·가격을 CardItem 슬롯으로 렌더한다", () => {
    render(<ProductCard product={product} />);
    const card = screen.getByTestId("card-item");
    expect(card).toHaveTextContent("무선 키보드");
    expect(card).toHaveTextContent("주변기기");
    expect(card).toHaveTextContent("39,000원");
  });

  it("상태 배지를 표시한다", () => {
    render(<ProductCard product={product} />);
    expect(screen.getByTestId("status-badge")).toHaveTextContent("ACTIVE");
  });
});
