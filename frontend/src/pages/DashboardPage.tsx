// 대시보드 — 최근 상품/회원을 도메인 카드 그리드로 요약 표시 (FR-DASH-03).
// 카드들은 공통 CardItem 파생 컴포넌트(components/cards/)만 사용한다.

import { PageHeader } from "../components/common/PageHeader";
import { ProductCard } from "../components/cards/ProductCard";
import { UserCard } from "../components/cards/UserCard";
import { useProducts } from "../hooks/useProducts";
import { useUsers } from "../hooks/useUsers";

export function DashboardPage() {
  const { products, loading: productsLoading } = useProducts();
  const { users, loading: usersLoading } = useUsers();

  return (
    <section>
      <PageHeader title="대시보드" description="상품·회원 현황을 한눈에 봅니다." />

      <h2 className="dashboard__section-title">최근 상품</h2>
      {productsLoading ? (
        <p>불러오는 중…</p>
      ) : (
        <div className="card-grid">
          {products.slice(0, 4).map((p) => (
            <ProductCard key={p.id} product={p} />
          ))}
        </div>
      )}

      <h2 className="dashboard__section-title">최근 회원</h2>
      {usersLoading ? (
        <p>불러오는 중…</p>
      ) : (
        <div className="card-grid">
          {users.slice(0, 4).map((u) => (
            <UserCard key={u.id} user={u} />
          ))}
        </div>
      )}
    </section>
  );
}
