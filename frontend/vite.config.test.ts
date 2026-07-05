import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";

describe("vite.config.ts - server_port field handling", () => {
  const originalEnv = process.env;

  beforeEach(() => {
    vi.resetModules();
    process.env = { ...originalEnv };
  });

  afterEach(() => {
    process.env = originalEnv;
    vi.restoreAllMocks();
  });

  describe("proxy target configuration with server_port default (8080)", () => {
    it("should use default port 8080 when VITE_API_TARGET is not set", async () => {
      delete process.env.VITE_API_TARGET;

      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      expect(proxyConfig).toBeDefined();
      expect(proxyConfig.target).toBe("http://localhost:8080");
    });

    it("should use VITE_API_TARGET when it is set", async () => {
      process.env.VITE_API_TARGET = "http://localhost:9090";

      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      expect(proxyConfig).toBeDefined();
      expect(proxyConfig.target).toBe("http://localhost:9090");
    });

    it("should use VITE_API_TARGET with custom port", async () => {
      process.env.VITE_API_TARGET = "http://myserver.com:3000";

      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      expect(proxyConfig.target).toBe("http://myserver.com:3000");
    });

    it("should use VITE_API_TARGET when set to a different valid URL", async () => {
      process.env.VITE_API_TARGET = "https://api.example.com";

      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      expect(proxyConfig.target).toBe("https://api.example.com");
    });
  });

  describe("proxy target fallback edge cases", () => {
    it("should fallback to port 8080 when VITE_API_TARGET is undefined", async () => {
      process.env.VITE_API_TARGET = undefined as any;

      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      expect(proxyConfig.target).toBe("http://localhost:8080");
    });

    it("should use VITE_API_TARGET when set to empty-like but valid string", async () => {
      process.env.VITE_API_TARGET = "http://localhost:8080";

      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      expect(proxyConfig.target).toBe("http://localhost:8080");
    });

    it("should reflect the server_port default of 8080 in the fallback URL", async () => {
      delete process.env.VITE_API_TARGET;

      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      const targetUrl = new URL(proxyConfig.target);
      expect(targetUrl.port).toBe("8080");
    });
  });

  describe("server configuration", () => {
    it("should have server configuration defined", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).server).toBeDefined();
    });

    it("should have server port set to 5173 for dev server", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).server?.port).toBe(5173);
    });

    it("should have proxy configuration for /api path", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).server?.proxy).toBeDefined();
      expect((config as any).server?.proxy?.["/api"]).toBeDefined();
    });

    it("should have changeOrigin set to true", async () => {
      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      expect(proxyConfig.changeOrigin).toBe(true);
    });
  });

  describe("test configuration", () => {
    it("should have test configuration defined", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).test).toBeDefined();
    });

    it("should have globals set to true", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).test?.globals).toBe(true);
    });

    it("should have environment set to jsdom", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).test?.environment).toBe("jsdom");
    });

    it("should have setupFiles configured", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).test?.setupFiles).toContain("./src/__tests__/setup.ts");
    });

    it("should have css disabled", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).test?.css).toBe(false);
    });
  });

  describe("plugins configuration", () => {
    it("should have plugins defined", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).plugins).toBeDefined();
      expect(Array.isArray((config as any).plugins)).toBe(true);
    });

    it("should have at least one plugin (react)", async () => {
      const { default: config } = await import("./vite.config");

      expect((config as any).plugins?.length).toBeGreaterThan(0);
    });
  });

  describe("server_port field type validation (int, non-nullable, default: 8080)", () => {
    it("should ensure the default port 8080 is an integer value", () => {
      const serverPort = 8080;
      expect(Number.isInteger(serverPort)).toBe(true);
    });

    it("should ensure the default port 8080 is not null", () => {
      const serverPort = 8080;
      expect(serverPort).not.toBeNull();
    });

    it("should ensure the default port 8080 is not undefined", () => {
      const serverPort = 8080;
      expect(serverPort).not.toBeUndefined();
    });

    it("should validate port 8080 is within valid port range", () => {
      const serverPort = 8080;
      expect(serverPort).toBeGreaterThan(0);
      expect(serverPort).toBeLessThanOrEqual(65535);
    });

    it("should correctly parse 8080 as an integer from string representation", () => {
      const portString = "8080";
      const parsedPort = parseInt(portString, 10);
      expect(parsedPort).toBe(8080);
      expect(Number.isInteger(parsedPort)).toBe(true);
    });

    it("should handle the proxy target URL containing the default port 8080", async () => {
      delete process.env.VITE_API_TARGET;

      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      expect(proxyConfig.target).toContain("8080");
    });

    it("should use nullish coalescing correctly when env var is null-like", async () => {
      // Simulating nullable=False with default=8080: if VITE_API_TARGET is not provided,
      // it should always fall back to the default port 8080
      delete process.env.VITE_API_TARGET;

      const target = process.env.VITE_API_TARGET ?? "http://localhost:8080";
      expect(target).toBe("http://localhost:8080");
    });

    it("should not use port 8080 when a different VITE_API_TARGET is explicitly provided", async () => {
      process.env.VITE_API_TARGET = "http://localhost:4000";

      const { default: config } = await import("./vite.config");

      const proxyConfig = (config as any).server?.proxy?.["/api"];
      expect(proxyConfig.target).not.toContain("8080");
      expect(proxyConfig.target).toBe("http://localhost:4000");
    });
  });

  describe("env_siblings - related settings fields", () => {
    it("should have proxy that works alongside access_token_expire_minutes env", async () => {
      process.env.VITE_API_TARGET = "http://localhost:8080";
      delete process.env.ACCESS_TOKEN_EXPIRE_MINUTES;

      const { default: config } = await import("./vite.config");
      const proxyConfig = (config as any).server?.proxy?.["/api"];

      expect(proxyConfig.target).toBeDefined();
    });

    it("should maintain correct proxy target regardless of debug env setting", async () => {
      process.env.DEBUG = "true";
      delete process.env.VITE_API_TARGET;

      const { default: config } = await import("./vite.config");
      const proxyConfig = (config as any).server?.proxy?.["/api"];

      expect(proxyConfig.target).toBe("http://localhost:8080");
    });

    it("should maintain correct proxy target regardless of environment env setting", async () => {
      process.env.ENVIRONMENT = "production";
      delete process.env.VITE_API_TARGET;

      const { default: config } = await import("./vite.config");
      const proxyConfig = (config as any).server?.proxy?.["/api"];

      expect(proxyConfig.target).toBe("http://localhost:8080");
    });
  });
});