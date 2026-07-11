// frontend/src/components/cards/ProductCard.test.tsx

import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { ProductCard } from "./ProductCard";
import type { Product } from "../../types/product";

// Mock dependencies
vi.mock("../common/CardItem", () => ({
  CardItem: vi.fn(({ title, size, badge, footer }) => (
    <div data-testid="card-item">
      <div data-testid="card-title">{title}</div>
      <div data-testid="card-size">{size}</div>
      <div data-testid="card-badge">{badge}</div>
      <div data-testid="card-footer">{footer}</div>
    </div>
  )),
}));

vi.mock("../common/StatusBadge", () => ({
  StatusBadge: vi.fn(({ status }) => (
    <span data-testid="status-badge">{status}</span>
  )),
}));

vi.mock("../../utils/format", () => ({
  formatKRW: vi.fn((price: number) => `₩${price.toLocaleString()}`),
}));

import { CardItem } from "../common/CardItem";
import { StatusBadge } from "../common/StatusBadge";
import { formatKRW } from "../../utils/format";

const base_product: Product = {
  id: 1,
  name: "테스트 상품",
  price: 10000,
  stock: 5,
  status: "active",
};

describe("ProductCard", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("subtitle 필드 제거 후 렌더링", () => {
    it("subtitle prop 없이 CardItem 을 정상 렌더링해야 한다", () => {
      render(<ProductCard product={base_product} />);
      expect(screen.getByTestId("card-item")).toBeDefined();
    });

    it("CardItem 에 subtitle prop 을 전달하지 않아야 한다", () => {
      render(<ProductCard product={base_product} />);
      const card_item_calls = vi.mocked(CardItem).mock.calls;
      expect(card_item_calls.length).toBeGreaterThan(0);
      const passed_props = card_item_calls[0][0] as Record<string, unknown>;
      expect(passed_props).not.toHaveProperty("subtitle");
    });

    it("CardItem 에 title 을 올바르게 전달해야 한다", () => {
      render(<ProductCard product={base_product} />);
      expect(screen.getByTestId("card-title").textContent).toBe("테스트 상품");
    });

    it("CardItem 에 size='regular' 를 전달해야 한다", () => {
      render(<ProductCard product={base_product} />);
      expect(screen.getByTestId("card-size").textContent).toBe("regular");
    });
  });

  describe("badge 렌더링", () => {
    it("StatusBadge 를 product.status 와 함께 렌더링해야 한다", () => {
      render(<ProductCard product={base_product} />);
      expect(screen.getByTestId("status-badge").textContent).toBe("active");
    });

    it("status 가 'inactive' 인 경우 StatusBadge 에 전달해야 한다", () => {
      const product_inactive: Product = { ...base_product, status: "inactive" };
      render(<ProductCard product={product_inactive} />);
      expect(screen.getByTestId("status-badge").textContent).toBe("inactive");
    });

    it("status 가 'out_of_stock' 인 경우 StatusBadge 에 전달해야 한다", () => {
      const product_out_of_stock: Product = {
        ...base_product,
        status: "out_of_stock",
      };
      render(<ProductCard product={product_out_of_stock} />);
      expect(screen.getByTestId("status-badge").textContent).toBe(
        "out_of_stock"
      );
    });

    it("상태·등급 배지는 공통 StatusBadge 컴포넌트를 사용해야 한다(개별 배지 마크업 금지)", () => {
      render(<ProductCard product={base_product} />);
      expect(vi.mocked(StatusBadge)).toHaveBeenCalled();
    });
  });

  describe("footer 렌더링", () => {
    it("formatKRW 로 가격을 포맷하여 footer 에 표시해야 한다", () => {
      render(<ProductCard product={base_product} />);
      expect(vi.mocked(formatKRW)).toHaveBeenCalledWith(10000);
    });

    it("footer 에 재고 수량을 표시해야 한다", () => {
      render(<ProductCard product={base_product} />);
      const footer = screen.getByTestId("card-footer");
      expect(footer.textContent).toContain("재고");
      expect(footer.textContent).toContain("5");
    });

    it("footer 에 가격과 재고를 함께 표시해야 한다", () => {
      render(<ProductCard product={base_product} />);
      const footer = screen.getByTestId("card-footer");
      expect(footer.textContent).toContain("₩");
      expect(footer.textContent).toContain("재고");
    });

    it("재고가 0인 경우에도 footer 를 정상 렌더링해야 한다", () => {
      const product_no_stock: Product = { ...base_product, stock: 0 };
      render(<ProductCard product={product_no_stock} />);
      const footer = screen.getByTestId("card-footer");
      expect(footer.textContent).toContain("재고 0");
    });

    it("가격이 0원인 경우에도 footer 를 정상 렌더링해야 한다", () => {
      const product_free: Product = { ...base_product, price: 0 };
      render(<ProductCard product={product_free} />);
      expect(vi.mocked(formatKRW)).toHaveBeenCalledWith(0);
    });

    it("가격이 매우 큰 경우에도 footer 를 정상 렌더링해야 한다", () => {
      const product_expensive: Product = {
        ...base_product,
        price: 999999999,
      };
      render(<ProductCard product={product_expensive} />);
      expect(vi.mocked(formatKRW)).toHaveBeenCalledWith(999999999);
    });
  });

  describe("product name 엣지 케이스", () => {
    it("name 이 빈 문자열인 경우에도 렌더링해야 한다", () => {
      const product_no_name: Product = { ...base_product, name: "" };
      render(<ProductCard product={product_no_name} />);
      const card_item_calls = vi.mocked(CardItem).mock.calls;
      const passed_props = card_item_calls[0][0] as Record<string, unknown>;
      expect(passed_props.title).toBe("");
    });

    it("name 에 특수문자가 포함된 경우에도 렌더링해야 한다", () => {
      const product_special: Product = {
        ...base_product,
        name: "테스트 & 상품 <특별>",
      };
      render(<ProductCard product={product_special} />);
      expect(screen.getByTestId("card-title").textContent).toBe(
        "테스트 & 상품 <특별>"
      );
    });
  });

  describe("CardItem props 계약 검증", () => {
    it("CardItem 에 전달되는 props 에 subtitle 이 포함되지 않아야 한다", () => {
      render(<ProductCard product={base_product} />);
      const card_item_calls = vi.mocked(CardItem).mock.calls;
      const passed_props = card_item_calls[0][0] as Record<string, unknown>;
      expect("subtitle" in passed_props).toBe(false);
    });

    it("CardItem 에 필수 props(title, size, badge, footer) 가 모두 전달되어야 한다", () => {
      render(<ProductCard product={base_product} />);
      const card_item_calls = vi.mocked(CardItem).mock.calls;
      const passed_props = card_item_calls[0][0] as Record<string, unknown>;
      expect(passed_props).toHaveProperty("title");
      expect(passed_props).toHaveProperty("size");
      expect(passed_props).toHaveProperty("badge");
      expect(passed_props).toHaveProperty("footer");
    });

    it("subtitle 과 관련된 undefined 값이 CardItem 에 전달되지 않아야 한다", () => {
      render(<ProductCard product={base_product} />);
      const card_item_calls = vi.mocked(CardItem).mock.calls;
      const passed_props = card_item_calls[0][0] as Record<string, unknown>;
      expect(passed_props.subtitle).toBeUndefined();
    });
  });

  describe("다양한 stock 값 처리", () => {
    it("재고가 음수인 경우에도 렌더링해야 한다", () => {
      const product_negative_stock: Product = { ...base_product, stock: -1 };
      render(<ProductCard product={product_negative_stock} />);
      const footer = screen.getByTestId("card-footer");
      expect(footer.textContent).toContain("재고 -1");
    });

    it("재고가 대량인 경우에도 렌더링해야 한다", () => {
      const product_large_stock: Product = {
        ...base_product,
        stock: 100000,
      };
      render(<ProductCard product={product_large_stock} />);
      const footer = screen.getByTestId("card-footer");
      expect(footer.textContent).toContain("재고 100000");
    });
  });
});