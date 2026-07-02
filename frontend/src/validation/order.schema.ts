// 주문 응답 zod validation schema. 백엔드 schemas/order.py 와 동기화.
// 런타임에 API 응답 계약을 검증한다 — 백엔드 필드(total, coupon_code, status 등)가
// 바뀌면 types/order.ts 와 함께 이 스키마도 갱신되어야 한다.

import { z } from "zod";

export const orderStatusSchema = z.enum([
  "PENDING",
  "PAID",
  "SHIPPED",
  "DELIVERED",
  "CANCELLED",
]);

export const orderItemSchema = z.object({
  product_id: z.number().int(),
  unit_price: z.number().int().nonnegative(),
  quantity: z.number().int().positive(),
  line_total: z.number().int().nonnegative(),
});

export const orderSchema = z.object({
  id: z.number().int(),
  user_id: z.number().int(),
  status: orderStatusSchema,
  subtotal: z.number().int().nonnegative(),
  discount_amount: z.number().int().nonnegative(),
  total: z.number().int().nonnegative(),
  coupon_code: z.string().nullable(),
  items: z.array(orderItemSchema),
});

export const orderListResponseSchema = z.object({
  items: z.array(orderSchema),
  total: z.number().int().nonnegative(),
  page: z.number().int().positive(),
  size: z.number().int().positive(),
});
