// 앱 셸: 네비게이션 + 라우팅.

import { NavLink, Navigate, Route, Routes } from "react-router-dom";

import { AssistantPage } from "./pages/AssistantPage";
import { DashboardPage } from "./pages/DashboardPage";
import { OrdersPage } from "./pages/OrdersPage";
import { ProductsPage } from "./pages/ProductsPage";
import { UsersPage } from "./pages/UsersPage";

export default function App() {
  return (
    <div className="app">
      <aside className="app__sidebar">
        <h2 className="app__logo">ShopAdmin</h2>
        <nav className="app__nav">
          <NavLink to="/dashboard">대시보드</NavLink>
          <NavLink to="/products">상품</NavLink>
          <NavLink to="/orders">주문</NavLink>
          <NavLink to="/users">회원</NavLink>
          <NavLink to="/assistant">도우미</NavLink>
        </nav>
      </aside>
      <main className="app__content">
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/products" element={<ProductsPage />} />
          <Route path="/orders" element={<OrdersPage />} />
          <Route path="/users" element={<UsersPage />} />
          <Route path="/assistant" element={<AssistantPage />} />
        </Routes>
      </main>
    </div>
  );
}
