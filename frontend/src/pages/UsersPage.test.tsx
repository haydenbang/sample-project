import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { UsersPage } from "./UsersPage";
import { useUsers } from "../hooks/useUsers";
import type { User } from "../types/user";

vi.mock("../hooks/useUsers");
vi.mock("../components/common/DataTable", () => ({
  DataTable: ({ columns, rows }: { columns: unknown[]; rows: User[] }) => (
    <table>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id} data-testid={`user-row-${row.id}`}>
            <td data-testid={`user-grade-${row.id}`}>{row.grade}</td>
          </tr>
        ))}
      </tbody>
    </table>
  ),
}));
vi.mock("../components/common/PageHeader", () => ({
  PageHeader: ({ title }: { title: string }) => <header>{title}</header>,
}));
vi.mock("../components/common/StatusBadge", () => ({
  StatusBadge: ({ status }: { status: string }) => <span>{status}</span>,
}));

describe("UsersPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("should render page header with correct title", () => {
    vi.mocked(useUsers).mockReturnValue({
      users: [],
      loading: false,
      error: null,
    });

    render(<UsersPage />);
    expect(screen.getByText("회원 관리")).toBeInTheDocument();
  });

  it("should display loading state", () => {
    vi.mocked(useUsers).mockReturnValue({
      users: [],
      loading: true,
      error: null,
    });

    render(<UsersPage />);
    expect(screen.getByText("불러오는 중…")).toBeInTheDocument();
  });

  it("should display error message when error occurs", () => {
    const errorMessage = "사용자 조회 실패";
    vi.mocked(useUsers).mockReturnValue({
      users: [],
      loading: false,
      error: errorMessage,
    });

    render(<UsersPage />);
    expect(screen.getByRole("alert")).toHaveTextContent(errorMessage);
  });

  it("should render users table with all standard grades (BRONZE, GOLD, SILVER, VIP)", () => {
    const mockUsers: User[] = [
      {
        id: "1",
        email: "bronze@example.com",
        full_name: "Bronze User",
        role: "user",
        grade: "BRONZE",
        is_active: true,
      },
      {
        id: "2",
        email: "gold@example.com",
        full_name: "Gold User",
        role: "user",
        grade: "GOLD",
        is_active: true,
      },
      {
        id: "3",
        email: "silver@example.com",
        full_name: "Silver User",
        role: "user",
        grade: "SILVER",
        is_active: true,
      },
      {
        id: "4",
        email: "vip@example.com",
        full_name: "VIP User",
        role: "admin",
        grade: "VIP",
        is_active: true,
      },
    ];

    vi.mocked(useUsers).mockReturnValue({
      users: mockUsers,
      loading: false,
      error: null,
    });

    render(<UsersPage />);

    expect(screen.getByTestId("user-grade-1")).toHaveTextContent("BRONZE");
    expect(screen.getByTestId("user-grade-2")).toHaveTextContent("GOLD");
    expect(screen.getByTestId("user-grade-3")).toHaveTextContent("SILVER");
    expect(screen.getByTestId("user-grade-4")).toHaveTextContent("VIP");
  });

  it("should handle new PLATINUM grade value correctly", () => {
    const mockUsers: User[] = [
      {
        id: "5",
        email: "platinum@example.com",
        full_name: "Platinum User",
        role: "admin",
        grade: "PLATINUM",
        is_active: true,
      },
    ];

    vi.mocked(useUsers).mockReturnValue({
      users: mockUsers,
      loading: false,
      error: null,
    });

    render(<UsersPage />);

    expect(screen.getByTestId("user-grade-5")).toHaveTextContent("PLATINUM");
  });

  it("should render all five enum values when users have different grades", () => {
    const mockUsers: User[] = [
      {
        id: "1",
        email: "bronze@example.com",
        full_name: "Bronze User",
        role: "user",
        grade: "BRONZE",
        is_active: true,
      },
      {
        id: "2",
        email: "gold@example.com",
        full_name: "Gold User",
        role: "user",
        grade: "GOLD",
        is_active: true,
      },
      {
        id: "3",
        email: "platinum@example.com",
        full_name: "Platinum User",
        role: "admin",
        grade: "PLATINUM",
        is_active: true,
      },
      {
        id: "4",
        email: "silver@example.com",
        full_name: "Silver User",
        role: "user",
        grade: "SILVER",
        is_active: true,
      },
      {
        id: "5",
        email: "vip@example.com",
        full_name: "VIP User",
        role: "admin",
        grade: "VIP",
        is_active: true,
      },
    ];

    vi.mocked(useUsers).mockReturnValue({
      users: mockUsers,
      loading: false,
      error: null,
    });

    render(<UsersPage />);

    expect(screen.getByTestId("user-grade-1")).toHaveTextContent("BRONZE");
    expect(screen.getByTestId("user-grade-2")).toHaveTextContent("GOLD");
    expect(screen.getByTestId("user-grade-3")).toHaveTextContent("PLATINUM");
    expect(screen.getByTestId("user-grade-4")).toHaveTextContent("SILVER");
    expect(screen.getByTestId("user-grade-5")).toHaveTextContent("VIP");
  });

  it("should not display table when loading or error state is true", () => {
    vi.mocked(useUsers).mockReturnValue({
      users: [],
      loading: true,
      error: null,
    });

    const { rerender } = render(<UsersPage />);
    expect(screen.queryByRole("table")).not.toBeInTheDocument();

    vi.mocked(useUsers).mockReturnValue({
      users: [],
      loading: false,
      error: "An error occurred",
    });

    rerender(<UsersPage />);
    expect(screen.queryByRole("table")).not.toBeInTheDocument();
  });

  it("should render empty table when users array is empty", () => {
    vi.mocked(useUsers).mockReturnValue({
      users: [],
      loading: false,
      error: null,
    });

    render(<UsersPage />);
    expect(screen.getByRole("table")).toBeInTheDocument();
    expect(screen.queryByTestId(/user-row-/)).not.toBeInTheDocument();
  });

  it("should handle mixed user data with various grades and statuses", () => {
    const mockUsers: User[] = [
      {
        id: "1",
        email: "active-bronze@example.com",
        full_name: "Active Bronze",
        role: "user",
        grade: "BRONZE",
        is_active: true,
      },
      {
        id: "2",
        email: "inactive-platinum@example.com",
        full_name: "Inactive Platinum",
        role: "user",
        grade: "PLATINUM",
        is_active: false,
      },
      {
        id: "3",
        email: "active-vip@example.com",
        full_name: "Active VIP",
        role: "admin",
        grade: "VIP",
        is_active: true,
      },
    ];

    vi.mocked(useUsers).mockReturnValue({
      users: mockUsers,
      loading: false,
      error: null,
    });

    render(<UsersPage />);

    expect(screen.getByTestId("user-row-1")).toBeInTheDocument();
    expect(screen.getByTestId("user-row-2")).toBeInTheDocument();
    expect(screen.getByTestId("user-row-3")).toBeInTheDocument();
    expect(screen.getByTestId("user-grade-2")).toHaveTextContent("PLATINUM");
  });
});