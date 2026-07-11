import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { UserCard } from "./UserCard";
import type { User } from "../../types/user";

// Mock dependencies
vi.mock("../common/CardItem", () => ({
  CardItem: ({
    title,
    size,
    badge,
    footer,
    subtitle,
  }: {
    title: string;
    size: string;
    badge?: React.ReactNode;
    footer?: React.ReactNode;
    subtitle?: unknown;
  }) => (
    <div data-testid="card-item">
      <span data-testid="card-title">{title}</span>
      <span data-testid="card-size">{size}</span>
      {badge && <div data-testid="card-badge">{badge}</div>}
      {footer && <div data-testid="card-footer">{footer}</div>}
      {subtitle !== undefined && (
        <span data-testid="card-subtitle">{String(subtitle)}</span>
      )}
    </div>
  ),
}));

vi.mock("../common/StatusBadge", () => ({
  StatusBadge: ({ status }: { status: string }) => (
    <span data-testid="status-badge">{status}</span>
  ),
}));

const make_user = (overrides: Partial<User> = {}): User => ({
  id: 1,
  full_name: "홍길동",
  email: "hong@example.com",
  role: "admin",
  grade: "gold",
  is_active: true,
  ...overrides,
});

describe("UserCard", () => {
  describe("subtitle prop removal", () => {
    it("does not pass subtitle prop to CardItem", () => {
      const user = make_user();
      const { container } = render(<UserCard user={user} />);
      const subtitle_element = container.querySelector(
        "[data-testid='card-subtitle']"
      );
      expect(subtitle_element).toBeNull();
    });

    it("renders without subtitle even when user has extra fields", () => {
      const user = make_user({ full_name: "김철수" });
      render(<UserCard user={user} />);
      expect(screen.queryByTestId("card-subtitle")).toBeNull();
    });
  });

  describe("title rendering", () => {
    it("renders user full_name as title", () => {
      const user = make_user({ full_name: "홍길동" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-title")).toHaveTextContent("홍길동");
    });

    it("renders user full_name with special characters", () => {
      const user = make_user({ full_name: "O'Brien Smith-Jones" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-title")).toHaveTextContent(
        "O'Brien Smith-Jones"
      );
    });

    it("renders user full_name when it is a long string", () => {
      const long_name = "가".repeat(100);
      const user = make_user({ full_name: long_name });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-title")).toHaveTextContent(long_name);
    });
  });

  describe("size prop", () => {
    it("passes size as 'regular' to CardItem", () => {
      const user = make_user();
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-size")).toHaveTextContent("regular");
    });
  });

  describe("badge rendering", () => {
    it("renders StatusBadge with user grade", () => {
      const user = make_user({ grade: "gold" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("status-badge")).toHaveTextContent("gold");
    });

    it("renders StatusBadge with silver grade", () => {
      const user = make_user({ grade: "silver" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("status-badge")).toHaveTextContent("silver");
    });

    it("renders StatusBadge with bronze grade", () => {
      const user = make_user({ grade: "bronze" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("status-badge")).toHaveTextContent("bronze");
    });

    it("renders badge container via CardItem", () => {
      const user = make_user();
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-badge")).toBeInTheDocument();
    });
  });

  describe("footer rendering", () => {
    it("renders email in footer", () => {
      const user = make_user({ email: "hong@example.com" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-footer")).toHaveTextContent(
        "hong@example.com"
      );
    });

    it("renders role in footer", () => {
      const user = make_user({ role: "admin" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-footer")).toHaveTextContent("admin");
    });

    it("renders '활성' when user is_active is true", () => {
      const user = make_user({ is_active: true });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-footer")).toHaveTextContent("활성");
    });

    it("renders '비활성' when user is_active is false", () => {
      const user = make_user({ is_active: false });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-footer")).toHaveTextContent("비활성");
    });

    it("renders all footer fields separated by dots", () => {
      const user = make_user({
        email: "test@test.com",
        role: "member",
        is_active: true,
      });
      render(<UserCard user={user} />);
      const footer = screen.getByTestId("card-footer");
      expect(footer).toHaveTextContent("test@test.com");
      expect(footer).toHaveTextContent("member");
      expect(footer).toHaveTextContent("활성");
    });
  });

  describe("is_active edge cases", () => {
    it("correctly shows 비활성 for explicitly false is_active", () => {
      const user = make_user({ is_active: false });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-footer")).not.toHaveTextContent("활성");
      expect(screen.getByTestId("card-footer")).toHaveTextContent("비활성");
    });

    it("correctly shows 활성 for true is_active", () => {
      const user = make_user({ is_active: true });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-footer")).toHaveTextContent("활성");
      expect(screen.getByTestId("card-footer")).not.toHaveTextContent("비활성");
    });
  });

  describe("overall CardItem integration", () => {
    it("renders the CardItem container", () => {
      const user = make_user();
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-item")).toBeInTheDocument();
    });

    it("renders full card with all expected sections", () => {
      const user = make_user({
        full_name: "이영희",
        email: "lee@example.com",
        role: "user",
        grade: "silver",
        is_active: false,
      });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-item")).toBeInTheDocument();
      expect(screen.getByTestId("card-title")).toHaveTextContent("이영희");
      expect(screen.getByTestId("card-badge")).toBeInTheDocument();
      expect(screen.getByTestId("status-badge")).toHaveTextContent("silver");
      expect(screen.getByTestId("card-footer")).toHaveTextContent(
        "lee@example.com"
      );
      expect(screen.getByTestId("card-footer")).toHaveTextContent("user");
      expect(screen.getByTestId("card-footer")).toHaveTextContent("비활성");
      expect(screen.queryByTestId("card-subtitle")).toBeNull();
    });

    it("does not render any subtitle-related content regardless of user data", () => {
      const user = make_user();
      const { container } = render(<UserCard user={user} />);
      // subtitle prop should be completely absent from the rendered output
      expect(container.querySelector("[data-testid='card-subtitle']")).toBeNull();
    });
  });

  describe("role variations", () => {
    it("renders admin role in footer", () => {
      const user = make_user({ role: "admin" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-footer")).toHaveTextContent("admin");
    });

    it("renders user role in footer", () => {
      const user = make_user({ role: "user" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-footer")).toHaveTextContent("user");
    });

    it("renders manager role in footer", () => {
      const user = make_user({ role: "manager" });
      render(<UserCard user={user} />);
      expect(screen.getByTestId("card-footer")).toHaveTextContent("manager");
    });
  });
});