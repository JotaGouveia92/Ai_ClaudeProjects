import { describe, expect, it } from "vitest";

import { describeRun } from "@/components/run-status";
import { type Stage, stages } from "@/components/stages";
import { contentSecurityPolicy } from "@/server/csp";
import { env } from "@/server/env";

const valid = {
  APP_URL: "https://studio.example",
  STUDIO_API_URL: "http://api:8000",
  SUPABASE_URL: "https://x.supabase.co",
  SUPABASE_PUBLISHABLE_KEY: "sb_publishable_x",
};

describe("environment", () => {
  it("accepts a complete configuration", () => {
    expect(env(valid)).toEqual(valid);
  });

  it("refuses a Supabase secret key and does not print it", () => {
    const attempt = () => env({ ...valid, SUPABASE_PUBLISHABLE_KEY: "sb_secret_abc" });
    expect(attempt).toThrow(/publishable key/);
    expect(attempt).not.toThrow(/sb_secret_abc/);
  });

  it("names every missing variable", () => {
    expect(() => env({})).toThrow(/APP_URL.*STUDIO_API_URL.*SUPABASE_URL/);
  });
});

describe("content security policy", () => {
  it("allows no inline or evaluated code in production", () => {
    const policy = contentSecurityPolicy("abc", false);
    expect(policy).toContain("'nonce-abc'");
    expect(policy).not.toMatch(/unsafe/);
    expect(policy).toContain("frame-ancestors 'none'");
  });
});

describe("run status", () => {
  it("explains a known failure and falls back for an unknown one", () => {
    const failed = (error_code: string) =>
      describeRun({ status: "failed", error_code }, stages[0]!).next;
    expect(failed("monthly_token_limit_reached")).toContain("monthly AI allowance");
    expect(failed("ai_key_missing")).toContain("no key yet");
    expect(failed("agent_output_invalid")).toContain("after one correction");
    expect(failed("something_new")).toContain("could not be completed");
  });

  it("names the specialist at work and what the person should read", () => {
    const next = (status: "running" | "awaiting_approval") =>
      describeRun({ status, error_code: null }, stages[2]!).next;
    expect(next("running")).toContain("UX strategist");
    expect(next("awaiting_approval")).toContain("page plan");
  });

  it("says what was approved, and whether anything follows", () => {
    const done = (stage: Stage) => describeRun({ status: "succeeded", error_code: null }, stage);
    expect(done(stages[2]!).label).toBe("Page plan approved");
    expect(done(stages[2]!).next).toContain("Start again");
    expect(done(stages.at(-1)!).next).toContain("Every stage is approved");
  });
});
