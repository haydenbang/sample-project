// 상품 타입. 백엔드 schemas/product.py 와 동기화.

export type ProductStatus = "DRAFT" | "ACTIVE" | "SOLD_OUT" | "ARCHIVED";

export interface Product {
  id: number;
  name: string;
  category: string;
  price: number;
  stock: number;
  status: ProductStatus;
}

export interface ProductListResponse {
  items: Product[];
  total: number;
  page: number;
  size: number;
}

// AI 상품 설명 생성 응답. 백엔드 schemas/product.py ProductAiDescriptionOut 과 동기화.
export interface ProductAiDescription {
  product_id: number;
  description_md: string;
  source: "anthropic" | "fallback";
}
