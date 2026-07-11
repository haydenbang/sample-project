// 회원 카드 — 공통 CardItem 을 회원 도메인으로 확장한 파생 컴포넌트.
// CardItem 의 props 계약이 바뀌면 이 컴포넌트와 사용 페이지가 함께 영향받는다.

import { CardItem } from "../common/CardItem";
import { StatusBadge } from "../common/StatusBadge";
import type { User } from "../../types/user";

export function UserCard({ user }: { user: User }) {
  return (
    <CardItem
      title={user.full_name}
      size="regular"
      badge={<StatusBadge status={user.grade} />}
      footer={<span>{user.email} · {user.role} · {user.is_active ? "활성" : "비활성"}</span>}
    />
  );
}
