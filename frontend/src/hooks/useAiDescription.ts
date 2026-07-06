// AI 상품 설명 생성 훅 (TanStack Query mutation).
// POST /api/products/{id}/description/ai — docs/api-spec.md §2 매핑.

import { useMutation } from "@tanstack/react-query";

import { api } from "../api/client";

export function useAiDescription() {
  const mutation = useMutation({
    mutationFn: (productId: number) => api.generateProductDescription(productId),
  });

  return {
    generate: mutation.mutate,
    description: mutation.data ?? null,
    generating: mutation.isPending,
    error: mutation.error ? mutation.error.message : null,
  };
}
