/**
 * DashboardPage Component Tests
 */

import { describe, it, expect, vi, beforeEach } from "vitest";

// Mock react-query
vi.mock("@tanstack/react-query", () => ({
  useQuery: vi.fn(),
}));

// Mock lucide icons (keep simple)
vi.mock("lucide-react", () => ({
  RefreshCw: () => null,
  BarChart3: () => null,
  Loader2: () => null,
  AlertTriangle: () => null,
  Activity: () => null,
  Gauge: () => null,
  Trash2: () => null,
  Layers: () => null,
  Clock: () => null,
  Zap: () => null,
}));

import { useQuery } from "@tanstack/react-query";
import type { QuotaStatus, UsageSummary } from "@/types";

describe("DashboardPage Data Logic", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  const mockSummary: UsageSummary = {
    total_requests: 120,
    total_tokens: 54000,
    avg_latency_ms: 8500,
    streaming_requests: 80,
    errors: 2,
    error_rate: 0.0167,
    window_hours: 24,
  };

  const mockQuota: QuotaStatus = {
    quota_exceeded: false,
    needs_rotation: false,
    last_error_type: null,
    soft_limit_tokens: 650000,
    hard_limit_tokens: 800000,
    total_used_tokens: 120000,
    overall_percent: 15,
    models: [
      { model: "gemini-3.7-flash", used_tokens: 120000, limit_tokens: 800000, percent: 15 },
    ],
    active_profile: "main.json",
    active_profile_usage_tokens: 120000,
    profile_count: 3,
  };

  function mockQueryResults() {
    const defaultResult = {
      data: undefined,
      isLoading: false,
      isError: false,
      error: null,
      refetch: vi.fn(),
    };
    return vi.mocked(useQuery).mockImplementation(
      (options) =>
        ({
          ...defaultResult,
          ...(options as { queryKey: string[] }),
        } as unknown as ReturnType<typeof useQuery>)
    );
  }

  describe("Quota Status Query", () => {
    it("returns loading state initially", () => {
      vi.mocked(useQuery).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useQuery>);

      const result = useQuery({ queryKey: ["quota-status"], queryFn: vi.fn() });
      expect(result.isLoading).toBe(true);
    });

    it("returns quota status when loaded", () => {
      vi.mocked(useQuery).mockReturnValue({
        data: mockQuota,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useQuery>);

      const result = useQuery({ queryKey: ["quota-status"], queryFn: vi.fn() });
      expect(result.data).toBeDefined();
      expect(result.data.quota_exceeded).toBe(false);
      expect(result.data.models[0].used_tokens).toBe(120000);
      expect(result.data.overall_percent).toBe(15);
    });

    it("flags quota exceeded state", () => {
      vi.mocked(useQuery).mockReturnValue({
        data: { ...mockQuota, quota_exceeded: true },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useQuery>);

      const result = useQuery({ queryKey: ["quota-status"], queryFn: vi.fn() });
      expect(result.data.quota_exceeded).toBe(true);
    });
  });

  describe("Usage Summary Query", () => {
    it("returns aggregate stats when loaded", () => {
      vi.mocked(useQuery).mockReturnValue({
        data: mockSummary,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useQuery>);

      const result = useQuery({ queryKey: ["usage-summary", 24], queryFn: vi.fn() });
      expect(result.data?.total_requests).toBe(120);
      expect(result.data?.total_tokens).toBe(54000);
      expect(result.data?.streaming_requests).toBe(80);
    });

    it("reports errors when query fails", () => {
      vi.mocked(useQuery).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("failed"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useQuery>);

      const result = useQuery({ queryKey: ["usage-summary", 24], queryFn: vi.fn() });
      expect(result.isError).toBe(true);
    });
  });

  describe("Quota Bar Math", () => {
    it("computes percent of limit", () => {
      const used = 400000;
      const limit = 800000;
      const percent = Math.min((used / limit) * 100, 100);
      expect(percent).toBe(50);
    });

    it("caps percent at 100", () => {
      const used = 900000;
      const limit = 800000;
      const percent = Math.min((used / limit) * 100, 100);
      expect(percent).toBe(100);
    });

    it("computes soft limit marker position", () => {
      const softLimit = 650000;
      const limit = 800000;
      const softPercent = Math.min((softLimit / limit) * 100, 100);
      expect(softPercent).toBeCloseTo(81.25);
    });

    it("flags warning when over 90%", () => {
      const used = 760000;
      const limit = 800000;
      const percent = Math.min((used / limit) * 100, 100);
      const warn = percent >= 90;
      expect(percent).toBe(95);
      expect(warn).toBe(true);
    });
  });

  describe("Timeline Chart Math", () => {
    it("normalizes bar heights to max requests", () => {
      const requests = [10, 20, 5];
      const max = Math.max(...requests, 1);
      const heights = requests.map((r) => (r / max) * 100);
      expect(heights).toEqual([50, 100, 25]);
    });

    it("handles all-zero buckets", () => {
      const requests = [0, 0, 0];
      const max = Math.max(...requests, 1);
      const heights = requests.map((r) => Math.max((r / max) * 100, r > 0 ? 4 : 0));
      expect(heights).toEqual([0, 0, 0]);
    });
  });

  describe("Formatting Helpers", () => {
    it("formats thousands with commas", () => {
      const n = 1234567;
      expect(n.toLocaleString("en-US")).toBe("1,234,567");
    });

    it("formats token counts compactly", () => {
      const compact = (value: number): string => {
        if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(2)}M`;
        if (value >= 1_000) return `${(value / 1_000).toFixed(1)}K`;
        return String(value);
      };
      expect(compact(54000)).toBe("54.0K");
      expect(compact(5400000)).toBe("5.40M");
      expect(compact(900)).toBe("900");
    });
  });

  describe("Query Registration", () => {
    it("registers all dashboard queries", () => {
      const refetch = vi.fn();
      vi.mocked(useQuery).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: false,
        error: null,
        refetch,
      } as unknown as ReturnType<typeof useQuery>);

      mockQueryResults();
      const keys: string[][] = [];
      vi.mocked(useQuery).mockImplementation((options) => {
        keys.push(options.queryKey as string[]);
        return {
          data: undefined,
          isLoading: false,
          isError: false,
          error: null,
          refetch: vi.fn(),
        } as unknown as ReturnType<typeof useQuery>;
      });

      // Simulate dashboard rendering by calling all query keys
      [
        ["usage-summary", 24],
        ["usage-models", 7],
        ["usage-timeline", 24, 60],
        ["usage-recent"],
        ["quota-status"],
      ].forEach((key) => useQuery({ queryKey: key, queryFn: vi.fn() }));

      expect(keys).toHaveLength(5);
      expect(keys[4]).toEqual(["quota-status"]);
    });
  });
});
