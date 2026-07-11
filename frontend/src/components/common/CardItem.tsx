// 공통 카드 컴포넌트 (기반).
// 도메인 카드(components/cards/ 의 ProductCard·UserCard 등)는 이 컴포넌트를
// 조합해 만든다. props 계약을 바꾸면 모든 파생 카드와 그 사용 페이지가
// 연쇄로 영향받는다. (변경 영향도 데모: scenario/common-card-refactor)

import type { ReactNode } from "react";

import "./CardItem.css";

export interface CardItemProps {
  /** 카드 제목 */
  title: string;
  /** 카드 밀도 — 목록 밀집 표시(compact) 도입으로 필수화 */
  size: "compact" | "regular";
  /** 제목 아래 보조 설명 (구 subtitle — 명칭 정리) */
  description?: string;
  /** 우상단 배지 영역 (StatusBadge 등) */
  badge?: ReactNode;
  /** 하단 푸터 영역 (메타 정보·액션) */
  footer?: ReactNode;
  /** 본문 영역 */
  children?: ReactNode;
}

export function CardItem({ title, size, description, badge, footer, children }: CardItemProps) {
  return (
    <article className={`card-item card-item--${size}`} data-testid="card-item">
      <div className="card-item__head">
        <div>
          <h3 className="card-item__title">{title}</h3>
          {description && <p className="card-item__subtitle">{description}</p>}
        </div>
        {badge && <div className="card-item__badge">{badge}</div>}
      </div>
      {children && <div className="card-item__body">{children}</div>}
      {footer && <div className="card-item__footer">{footer}</div>}
    </article>
  );
}
