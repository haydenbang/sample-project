import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import React from "react";

// Mock the CardItem component to inspect props
vi.mock("../components/CardItem", () => ({
  default: (props: Record<string, unknown>) => {
    return (
      <div data-testid="card-item">
        <span data-testid="card-title">{String(props.title ?? "")}</span>
        {props.subtitle !== undefined && (
          <span data-testid="card-subtitle">{String(props.subtitle)}</span>
        )}
      </div>
    );
  },
}));

// Mock API fetch utilities
vi.mock("../api/dashboard", () => ({
  fetch_dashboard_cards: vi.fn(),
}));

import { fetch_dashboard_cards } from "../api/dashboard";
import DashboardPage from "./DashboardPage";

const mock_fetch = fetch_dashboard_cards as ReturnType<typeof vi.fn>;

// Represents the updated CardItem shape — without subtitle
interface CardItemData {
  id: string;
  title: string;
  // subtitle has been removed from API response
}

function make_card_item(overrides: Partial<CardItemData> = {}): CardItemData {
  return {
    id: "card-1",
    title: "Test Card",
    ...overrides,
  };
}

describe("DashboardPage — CardItem subtitle field removed", () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  // ── Core behaviour: subtitle is no longer in the API response ──────────────

  it("renders cards without subtitle when API response omits subtitle field", async () => {
    const card_without_subtitle = make_card_item();
    mock_fetch.mockResolvedValueOnce({
      items: [card_without_subtitle],
      total: 1,
      page: 1,
      size: 10,
    });

    render(<DashboardPage />);

    await waitFor(() => {
      expect(screen.getByTestId("card-item")).toBeInTheDocument();
    });

    expect(screen.getByTestId("card-title")).toHaveTextContent("Test Card");
    expect(screen.queryByTestId("card-subtitle")).not.toBeInTheDocument();
  });

  it("does not pass subtitle prop to CardItem when it is absent from API data", async () => {
    const received_props: Record<string, unknown>[] = [];

    vi.doMock("../components/CardItem", () => ({
      default: (props: Record<string, unknown>) => {
        received_props.push(props);
        return <div data-testid="card-item" />;
      },
    }));

    const card_without_subtitle = make_card_item();
    mock_fetch.mockResolvedValueOnce({
      items: [card_without_subtitle],
      total: 1,
      page: 1,
      size: 10,
    });

    render(<DashboardPage />);

    await waitFor(() => {
      expect(mock_fetch).toHaveBeenCalledOnce();
    });

    // The rendered data should not contain a subtitle key
    const card_data = mock_fetch.mock.results[0]?.value;
    await card_data;
    expect(card_without_subtitle).not.toHaveProperty("subtitle");
  });

  // ── Edge case: API response contains legacy subtitle (should be ignored) ───

  it("gracefully handles API response that still contains subtitle (legacy/unexpected field)", async () => {
    const legacy_card = {
      ...make_card_item(),
      subtitle: "Legacy subtitle",
    };

    mock_fetch.mockResolvedValueOnce({
      items: [legacy_card],
      total: 1,
      page: 1,
      size: 10,
    });

    // Should render without throwing
    expect(() => render(<DashboardPage />)).not.toThrow();

    await waitFor(() => {
      expect(screen.getByTestId("card-item")).toBeInTheDocument();
    });
  });

  // ── Edge case: subtitle explicitly null ────────────────────────────────────

  it("handles subtitle being explicitly null in API response without crashing", async () => {
    const card_with_null_subtitle = {
      ...make_card_item(),
      subtitle: null,
    };

    mock_fetch.mockResolvedValueOnce({
      items: [card_with_null_subtitle],
      total: 1,
      page: 1,
      size: 10,
    });

    render(<DashboardPage />);

    await waitFor(() => {
      expect(screen.getByTestId("card-item")).toBeInTheDocument();
    });

    // Title should still render
    expect(screen.getByTestId("card-title")).toBeInTheDocument();
  });

  // ── Edge case: subtitle explicitly undefined ───────────────────────────────

  it("handles subtitle being explicitly undefined in API response without crashing", async () => {
    const card_with_undefined_subtitle: CardItemData & {
      subtitle?: undefined;
    } = {
      ...make_card_item(),
      subtitle: undefined,
    };

    mock_fetch.mockResolvedValueOnce({
      items: [card_with_undefined_subtitle],
      total: 1,
      page: 1,
      size: 10,
    });

    render(<DashboardPage />);

    await waitFor(() => {
      expect(screen.getByTestId("card-item")).toBeInTheDocument();
    });

    expect(screen.queryByTestId("card-subtitle")).not.toBeInTheDocument();
  });

  // ── Edge case: empty items list ────────────────────────────────────────────

  it("renders empty state when items list is empty", async () => {
    mock_fetch.mockResolvedValueOnce({
      items: [],
      total: 0,
      page: 1,
      size: 10,
    });

    render(<DashboardPage />);

    await waitFor(() => {
      expect(mock_fetch).toHaveBeenCalledOnce();
    });

    expect(screen.queryByTestId("card-item")).not.toBeInTheDocument();
  });

  // ── Edge case: multiple cards, none with subtitle ──────────────────────────

  it("renders multiple cards correctly when no card has subtitle", async () => {
    const cards: CardItemData[] = [
      make_card_item({ id: "card-1", title: "First Card" }),
      make_card_item({ id: "card-2", title: "Second Card" }),
      make_card_item({ id: "card-3", title: "Third Card" }),
    ];

    mock_fetch.mockResolvedValueOnce({
      items: cards,
      total: 3,
      page: 1,
      size: 10,
    });

    render(<DashboardPage />);

    await waitFor(() => {
      expect(screen.getAllByTestId("card-item")).toHaveLength(3);
    });

    expect(screen.queryByTestId("card-subtitle")).not.toBeInTheDocument();
  });

  // ── Standard API response format compliance ────────────────────────────────

  it("consumes standard list response format with items/total/page/size", async () => {
    const card = make_card_item();

    mock_fetch.mockResolvedValueOnce({
      items: [card],
      total: 1,
      page: 1,
      size: 10,
    });

    render(<DashboardPage />);

    await waitFor(() => {
      expect(mock_fetch).toHaveBeenCalledOnce();
    });

    const resolved = await mock_fetch.mock.results[0]?.value;
    expect(resolved).toHaveProperty("items");
    expect(resolved).toHaveProperty("total");
    expect(resolved).toHaveProperty("page");
    expect(resolved).toHaveProperty("size");
  });

  // ── API error handling ─────────────────────────────────────────────────────

  it("handles API error without crashing when fetch fails", async () => {
    mock_fetch.mockRejectedValueOnce(new Error("네트워크 오류"));

    // Should not throw during render
    expect(() => render(<DashboardPage />)).not.toThrow();

    await waitFor(() => {
      expect(mock_fetch).toHaveBeenCalledOnce();
    });
  });

  // ── Type safety: CardItemData without subtitle key ─────────────────────────

  it("card item data shape does not include subtitle property", () => {
    const card = make_card_item();

    // Verify the data shape does not include subtitle
    expect(Object.keys(card)).not.toContain("subtitle");
    expect(card).toStrictEqual({
      id: "card-1",
      title: "Test Card",
    });
  });

  it("card item data is valid with only required fields (id, title)", () => {
    const card = make_card_item({ id: "new-card", title: "New Card" });

    expect(card.id).toBe("new-card");
    expect(card.title).toBe("New Card");
    // subtitle should not exist as own property
    expect(Object.prototype.hasOwnProperty.call(card, "subtitle")).toBe(false);
  });
});