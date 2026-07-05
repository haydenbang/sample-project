import { describe, it, expect } from "vitest";
import type { UserGrade, UserRole, User, UserListResponse } from "./user";

describe("User Types", () => {
  describe("UserGrade enum", () => {
    it("should accept all valid UserGrade values", () => {
      const validGrades: UserGrade[] = [
        "BRONZE",
        "GOLD",
        "PLATINUM",
        "SILVER",
        "VIP",
      ];

      validGrades.forEach((grade) => {
        expect(grade).toBeDefined();
        expect(typeof grade).toBe("string");
      });
    });

    it("should include the new PLATINUM grade value", () => {
      const grade: UserGrade = "PLATINUM";
      expect(grade).toBe("PLATINUM");
    });

    it("should maintain all previous grade values", () => {
      const previousGrades: UserGrade[] = [
        "BRONZE",
        "GOLD",
        "SILVER",
        "VIP",
      ];

      previousGrades.forEach((grade) => {
        expect(["BRONZE", "GOLD", "PLATINUM", "SILVER", "VIP"]).toContain(
          grade
        );
      });
    });

    it("should have correct number of grade values", () => {
      const allGrades: UserGrade[] = [
        "BRONZE",
        "GOLD",
        "PLATINUM",
        "SILVER",
        "VIP",
      ];
      expect(allGrades).toHaveLength(5);
    });
  });

  describe("UserRole type", () => {
    it("should accept all valid UserRole values", () => {
      const validRoles: UserRole[] = ["ADMIN", "STAFF", "VIEWER"];

      validRoles.forEach((role) => {
        expect(role).toBeDefined();
        expect(typeof role).toBe("string");
      });
    });
  });

  describe("User interface", () => {
    it("should create a valid User with all required fields", () => {
      const user: User = {
        id: 1,
        email: "test@example.com",
        full_name: "Test User",
        role: "ADMIN",
        grade: "PLATINUM",
        is_active: true,
        created_at: "2024-01-01T00:00:00Z",
      };

      expect(user.id).toBe(1);
      expect(user.email).toBe("test@example.com");
      expect(user.grade).toBe("PLATINUM");
      expect(user.role).toBe("ADMIN");
    });

    it("should accept User with new PLATINUM grade", () => {
      const user: User = {
        id: 2,
        email: "platinum@example.com",
        full_name: "Platinum User",
        role: "VIEWER",
        grade: "PLATINUM",
        is_active: true,
        created_at: "2024-01-02T00:00:00Z",
      };

      expect(user.grade).toBe("PLATINUM");
    });

    it("should accept User with each grade value", () => {
      const grades: UserGrade[] = [
        "BRONZE",
        "GOLD",
        "PLATINUM",
        "SILVER",
        "VIP",
      ];

      grades.forEach((grade) => {
        const user: User = {
          id: 1,
          email: "test@example.com",
          full_name: "Test User",
          role: "ADMIN",
          grade: grade,
          is_active: true,
          created_at: "2024-01-01T00:00:00Z",
        };
        expect(user.grade).toBe(grade);
      });
    });

    it("should have correct User field types", () => {
      const user: User = {
        id: 1,
        email: "test@example.com",
        full_name: "Test User",
        role: "STAFF",
        grade: "GOLD",
        is_active: false,
        created_at: "2024-01-01T00:00:00Z",
      };

      expect(typeof user.id).toBe("number");
      expect(typeof user.email).toBe("string");
      expect(typeof user.full_name).toBe("string");
      expect(typeof user.role).toBe("string");
      expect(typeof user.grade).toBe("string");
      expect(typeof user.is_active).toBe("boolean");
      expect(typeof user.created_at).toBe("string");
    });
  });

  describe("UserListResponse interface", () => {
    it("should create a valid UserListResponse", () => {
      const response: UserListResponse = {
        items: [
          {
            id: 1,
            email: "user1@example.com",
            full_name: "User One",
            role: "ADMIN",
            grade: "VIP",
            is_active: true,
            created_at: "2024-01-01T00:00:00Z",
          },
          {
            id: 2,
            email: "user2@example.com",
            full_name: "User Two",
            role: "VIEWER",
            grade: "PLATINUM",
            is_active: true,
            created_at: "2024-01-02T00:00:00Z",
          },
        ],
        total: 2,
        page: 1,
        size: 10,
      };

      expect(response.items).toHaveLength(2);
      expect(response.total).toBe(2);
      expect(response.page).toBe(1);
      expect(response.size).toBe(10);
      expect(response.items[1].grade).toBe("PLATINUM");
    });

    it("should accept UserListResponse with empty items", () => {
      const response: UserListResponse = {
        items: [],
        total: 0,
        page: 1,
        size: 10,
      };

      expect(response.items).toHaveLength(0);
      expect(response.total).toBe(0);
    });

    it("should accept UserListResponse with users of all grades", () => {
      const response: UserListResponse = {
        items: [
          {
            id: 1,
            email: "bronze@example.com",
            full_name: "Bronze User",
            role: "VIEWER",
            grade: "BRONZE",
            is_active: true,
            created_at: "2024-01-01T00:00:00Z",
          },
          {
            id: 2,
            email: "platinum@example.com",
            full_name: "Platinum User",
            role: "VIEWER",
            grade: "PLATINUM",
            is_active: true,
            created_at: "2024-01-02T00:00:00Z",
          },
          {
            id: 3,
            email: "vip@example.com",
            full_name: "VIP User",
            role: "ADMIN",
            grade: "VIP",
            is_active: true,
            created_at: "2024-01-03T00:00:00Z",
          },
        ],
        total: 3,
        page: 1,
        size: 10,
      };

      const grades = response.items.map((item) => item.grade);
      expect(grades).toContain("BRONZE");
      expect(grades).toContain("PLATINUM");
      expect(grades).toContain("VIP");
    });

    it("should have correct UserListResponse field types", () => {
      const response: UserListResponse = {
        items: [],
        total: 100,
        page: 2,
        size: 25,
      };

      expect(Array.isArray(response.items)).toBe(true);
      expect(typeof response.total).toBe("number");
      expect(typeof response.page).toBe("number");
      expect(typeof response.size).toBe("number");
    });
  });

  describe("Type safety with new PLATINUM grade", () => {
    it("should handle API response with PLATINUM grade", () => {
      const apiResponse = {
        items: [
          {
            id: 1,
            email: "user@example.com",
            full_name: "Test User",
            role: "VIEWER",
            grade: "PLATINUM",
            is_active: true,
            created_at: "2024-01-01T00:00:00Z",
          },
        ],
        total: 1,
        page: 1,
        size: 10,
      };

      const response: UserListResponse = apiResponse;
      expect(response.items[0].grade).toBe("PLATINUM");
    });

    it("should properly type filter users by PLATINUM grade", () => {
      const users: User[] = [
        {
          id: 1,
          email: "bronze@example.com",
          full_name: "Bronze User",
          role: "VIEWER",
          grade: "BRONZE",
          is_active: true,
          created_at: "2024-01-01T00:00:00Z",
        },
        {
          id: 2,
          email: "platinum@example.com",
          full_name: "Platinum User",
          role: "VIEWER",
          grade: "PLATINUM",
          is_active: true,
          created_at: "2024-01-02T00:00:00Z",
        },
      ];

      const platinumUsers = users.filter(
        (user) => user.grade === "PLATINUM"
      ) as User[];
      expect(platinumUsers).toHaveLength(1);
      expect(platinumUsers[0].grade).toBe("PLATINUM");
    });
  });
});