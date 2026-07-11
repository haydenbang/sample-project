import { z } from "zod";

export const UserRoleSchema = z.enum(["admin", "user"]);
export const UserGradeSchema = z.enum(["BRONZE", "SILVER", "GOLD", "VIP"]);

export const UserOutSchema = z.object({
  id: z.number().int(),
  email: z.string().email(),
  full_name: z.string(),
  role: UserRoleSchema,
  grade: UserGradeSchema,
  is_active: z.boolean(),
  created_at: z.string().datetime(),
});

export const UserListOutSchema = z.object({
  items: z.array(UserOutSchema),
  total: z.number().int(),
  page: z.number().int(),
  size: z.number().int(),
});

export const UserGradeUpdateSchema = z.object({
  grade: UserGradeSchema,
});

export const OrderOutSchema = z.object({});

export type UserRole = z.infer<typeof UserRoleSchema>;
export type UserGrade = z.infer<typeof UserGradeSchema>;
export type UserOut = z.infer<typeof UserOutSchema>;
export type UserListOut = z.infer<typeof UserListOutSchema>;
export type UserGradeUpdate = z.infer<typeof UserGradeUpdateSchema>;
export type OrderOut = z.infer<typeof OrderOutSchema>;