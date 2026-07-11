// 공통 상태 배지 컴포넌트.
// Products/Orders/Users 페이지가 모두 이 컴포넌트를 사용한다.
// props 를 바꾸면 모든 사용처가 영향받는다.

import "./StatusBadge.css";

// 배지 톤 팔레트 — docs/design-guide.md §2 와 1:1.
// 톤을 추가/삭제하면 StatusBadge.css 의 .status-badge--{tone} 클래스와
// 디자인 가이드가 함께 바뀌어야 한다. (scenario/plan-design-change)
export type BadgeTone = "neutral" | "info" | "success" | "warning" | "danger" | "lowstock";

export interface StatusBadgeProps {
  /** 표시할 상태 코드 (예: ACTIVE, PAID, VIP) */
  status: string;
  /** 선택적 표시 라벨 (없으면 status 를 그대로 표시) */
  label?: string;
}

// 상태 코드 -> 색상 톤 매핑 (docs/design-guide.md §3)
const TONE: Record<string, BadgeTone> = {
  // product
  DRAFT: "neutral",
  ACTIVE: "success",
  SOLD_OUT: "danger",
  LOW_STOCK: "lowstock",
  ARCHIVED: "neutral",
  // order
  PENDING: "warning",
  PAID: "info",
  SHIPPED: "info",
  DELIVERED: "success",
  CANCELLED: "danger",
  // user grade
  BRONZE: "neutral",
  SILVER: "info",
  GOLD: "warning",
  VIP: "success",
};

export function StatusBadge({ status, label }: StatusBadgeProps) {
  const tone: BadgeTone = TONE[status] ?? "neutral";
  return (
    <span className={`status-badge status-badge--${tone}`} data-testid="status-badge">
      {label ?? status}
    </span>
  );
}
