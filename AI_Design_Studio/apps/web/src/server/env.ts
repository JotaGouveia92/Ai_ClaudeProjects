import "server-only";

import { z } from "zod";

const schema = z.object({
  APP_URL: z.url(),
  STUDIO_API_URL: z.url(),
  SUPABASE_URL: z.url(),
  // Safe to publish, but nothing in the browser needs it, so it stays here too.
  SUPABASE_PUBLISHABLE_KEY: z
    .string()
    .min(1)
    .refine((key) => !key.startsWith("sb_secret_"), "Use the publishable key, not the secret key"),
});

export type Env = z.infer<typeof schema>;

let cached: Env | undefined;

/** Read on first use, so a build needs no configuration and a misconfigured server fails clearly. */
export function env(source: Record<string, string | undefined> = process.env): Env {
  if (cached && source === process.env) return cached;
  const result = schema.safeParse(source);
  if (!result.success) {
    // Names and reasons only. Values may be secrets.
    const reasons = result.error.issues.map((i) => `${i.path.join(".")}: ${i.message}`);
    throw new Error(`Invalid environment: ${reasons.join("; ")}`);
  }
  if (source === process.env) cached = result.data;
  return result.data;
}
