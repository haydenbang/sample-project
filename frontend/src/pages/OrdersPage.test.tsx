import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import "@testing-library/jest-dom";
import { OrdersPage } from "./OrdersPage";
import { useOrders } from "../hooks/useOrders";
import type { Order } from "../types/order";

// Mock dependencies
vi.mock("../hooks/useOrders");
vi.mock("../components/common/DataTable", () => ({
  DataTable: ({ columns, rows, rowKey }: { columns: any[]; rows: any[]; rowKey: (r: any) => string }) => (
    <table>
      <thead>
        <tr>
          {columns.map((col: any) => (
            <th key={col.key}>{col.header}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row: any) => (
          <tr key={rowKey(row)}>
            {columns.map((col: any) => (
              <td key={col.key}>{col.render ? col.render(row) : row[col.key]}</td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  ),
}));
vi.mock("../components/common/PageHeader", () => ({
  PageHeader: ({ title, description }: { title: string; description: string }) => (
    <header>
      <h1>{title}</h1>
      <p>{description}</p>
    </header>
  ),
}));
vi.mock("../components/common/StatusBadge", () => ({
  StatusBadge: ({ status }: { status: string }) => <span data-testid="status-badge">{status}</span>,
}));
vi.mock("../utils/format", () => ({
  formatKRW: (value: number | null | undefined) => {
    if (value == null) return "₩0";
    return `₩${value.toLocaleString()}`;
  },
  formatDiscount: (subtotal: number | null | undefined, discount: number | null | undefined) => {
    if (!subtotal || !discount) return "0%";
    return `${Math.round((discount / subtotal) * 100)}%`;
  },
}));

const mockUseOrders = vi.mocked(useOrders);

const buildOrder = (overrides: Partial<Order> = {}): Order => ({
  id: "order-1",
  user_id: "user-123",
  status: "completed",
  subtotal: 10000,
  discount_amount: 1000,
  final_amount: 9000,
  ...overrides,
});

describe("OrdersPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("rendering states", () => {
    it("renders loading state", () => {
      mockUseOrders.mockReturnValue({ orders: [], loading: true, error: null });

      render(<OrdersPage />);

      expect(screen.getByText("불러오는 중…")).toBeInTheDocument();
    });

    it("renders error state", () => {
      mockUseOrders.mockReturnValue({ orders: [], loading: false, error: "서버 오류" });

      render(<OrdersPage />);

      const alert = screen.getByRole("alert");
      expect(alert).toHaveTextContent("서버 오류");
    });

    it("renders page header correctly", () => {
      mockUseOrders.mockReturnValue({ orders: [], loading: false, error: null });

      render(<OrdersPage />);

      expect(screen.getByText("주문 관리")).toBeInTheDocument();
      expect(screen.getByText("주문 내역과 결제 금액을 조회합니다.")).toBeInTheDocument();
    });

    it("renders table with correct column headers", () => {
      mockUseOrders.mockReturnValue({ orders: [], loading: false, error: null });

      render(<OrdersPage />);

      expect(screen.getByText("주문번호")).toBeInTheDocument();
      expect(screen.getByText("회원ID")).toBeInTheDocument();
      expect(screen.getByText("상태")).toBeInTheDocument();
      expect(screen.getByText("합계")).toBeInTheDocument();
      expect(screen.getByText("할인")).toBeInTheDocument();
      expect(screen.getByText("결제금액")).toBeInTheDocument();
    });

    it("does not render table when loading", () => {
      mockUseOrders.mockReturnValue({ orders: [], loading: true, error: null });

      render(<OrdersPage />);

      expect(screen.queryByRole("table")).not.toBeInTheDocument();
    });

    it("does not render table when error", () => {
      mockUseOrders.mockReturnValue({ orders: [], loading: false, error: "error" });

      render(<OrdersPage />);

      expect(screen.queryByRole("table")).not.toBeInTheDocument();
    });
  });

  describe("field: total removed — uses final_amount instead", () => {
    it("renders final_amount as 결제금액 column", () => {
      const order = buildOrder({ final_amount: 9000 });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      render(<OrdersPage />);

      expect(screen.getByText("결제금액")).toBeInTheDocument();
      expect(screen.getByText("₩9,000")).toBeInTheDocument();
    });

    it("does not render a '합계금액' column that relied on removed total field", () => {
      const order = buildOrder();
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      render(<OrdersPage />);

      // 'total' column should not exist; only subtotal/discount/final_amount columns are present
      expect(screen.queryByText("총액")).not.toBeInTheDocument();
      expect(screen.queryByText("total")).not.toBeInTheDocument();
    });

    it("renders subtotal column correctly without total field", () => {
      const order = buildOrder({ subtotal: 50000 });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      render(<OrdersPage />);

      expect(screen.getByText("합계")).toBeInTheDocument();
      expect(screen.getByText("₩50,000")).toBeInTheDocument();
    });
  });

  describe("edge cases: null and undefined values for final_amount", () => {
    it("handles final_amount as null gracefully", () => {
      const order = buildOrder({ final_amount: null as any });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      expect(() => render(<OrdersPage />)).not.toThrow();
      expect(screen.getByText("₩0")).toBeInTheDocument();
    });

    it("handles final_amount as undefined gracefully", () => {
      const order = buildOrder({ final_amount: undefined as any });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      expect(() => render(<OrdersPage />)).not.toThrow();
    });

    it("handles final_amount as 0", () => {
      const order = buildOrder({ final_amount: 0 });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      render(<OrdersPage />);

      // formatKRW(0) => "₩0"
      const zeroAmounts = screen.getAllByText("₩0");
      expect(zeroAmounts.length).toBeGreaterThan(0);
    });
  });

  describe("edge cases: null and undefined values for subtotal and discount_amount", () => {
    it("handles subtotal as null gracefully", () => {
      const order = buildOrder({ subtotal: null as any });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      expect(() => render(<OrdersPage />)).not.toThrow();
    });

    it("handles discount_amount as null gracefully", () => {
      const order = buildOrder({ discount_amount: null as any });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      expect(() => render(<OrdersPage />)).not.toThrow();
    });

    it("renders discount column with zero discount", () => {
      const order = buildOrder({ discount_amount: 0 });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      render(<OrdersPage />);

      // formatDiscount with 0 discount => "0%"
      expect(screen.getByText(/0%/)).toBeInTheDocument();
    });
  });

  describe("order status rendering", () => {
    it("renders status badge for each order", () => {
      const orders = [
        buildOrder({ id: "o-1", status: "completed" }),
        buildOrder({ id: "o-2", status: "pending" }),
        buildOrder({ id: "o-3", status: "cancelled" }),
      ];
      mockUseOrders.mockReturnValue({ orders, loading: false, error: null });

      render(<OrdersPage />);

      const badges = screen.getAllByTestId("status-badge");
      expect(badges).toHaveLength(3);
      expect(badges[0]).toHaveTextContent("completed");
      expect(badges[1]).toHaveTextContent("pending");
      expect(badges[2]).toHaveTextContent("cancelled");
    });

    it("handles new/unknown enum status values without crashing", () => {
      const order = buildOrder({ status: "refunded" as any });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      expect(() => render(<OrdersPage />)).not.toThrow();
      expect(screen.getByTestId("status-badge")).toHaveTextContent("refunded");
    });
  });

  describe("multiple orders rendering", () => {
    it("renders all orders passed from useOrders", () => {
      const orders = [
        buildOrder({ id: "o-1", user_id: "u-1", subtotal: 10000, discount_amount: 500, final_amount: 9500 }),
        buildOrder({ id: "o-2", user_id: "u-2", subtotal: 20000, discount_amount: 2000, final_amount: 18000 }),
      ];
      mockUseOrders.mockReturnValue({ orders, loading: false, error: null });

      render(<OrdersPage />);

      expect(screen.getByText("o-1")).toBeInTheDocument();
      expect(screen.getByText("o-2")).toBeInTheDocument();
      expect(screen.getByText("u-1")).toBeInTheDocument();
      expect(screen.getByText("u-2")).toBeInTheDocument();
    });

    it("renders empty table when orders array is empty", () => {
      mockUseOrders.mockReturnValue({ orders: [], loading: false, error: null });

      render(<OrdersPage />);

      expect(screen.getByRole("table")).toBeInTheDocument();
      const rows = screen.queryAllByRole("row");
      // Only the header row
      expect(rows).toHaveLength(1);
    });
  });

  describe("discount column rendering", () => {
    it("renders discount amount and percentage together", () => {
      const order = buildOrder({ subtotal: 10000, discount_amount: 1000, final_amount: 9000 });
      mockUseOrders.mockReturnValue({ orders: [order], loading: false, error: null });

      render(<OrdersPage />);

      // Discount cell should contain formatted amount and percentage
      expect(screen.getByText(/₩1,000/)).toBeInTheDocument();
      expect(screen.getByText(/10%/)).toBeInTheDocument();
    });
  });
});