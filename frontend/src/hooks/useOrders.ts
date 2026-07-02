// 주문 목록 데이터 훅 (TanStack Query).
// 응답을 zod schema 로 런타임 검증한다 — 백엔드 주문 응답 계약이 바뀌면
// types/order.ts, validation/order.schema.ts 와 함께 영향받는다.

import { useQuery } from "@tanstack/react-query";

import { api } from "../api/client";
import { orderListResponseSchema } from "../validation/order.schema";

export function useOrders(status?: string) {
  const query = useQuery({
    queryKey: ["orders", status],
    queryFn: async () => {
      const res = await api.getOrders({ status });
      // 런타임 계약 검증 — 백엔드 응답이 스키마와 다르면 즉시 오류로 드러남
      return orderListResponseSchema.parse(res);
    },
  });

  return {
    orders: query.data?.items ?? [],
    loading: query.isPending,
    error: query.error ? query.error.message : null,
    reload: query.refetch,
  };
}
