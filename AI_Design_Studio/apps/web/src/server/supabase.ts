import "server-only";

import { createServerClient, type CookieOptions } from "@supabase/ssr";
import { cookies } from "next/headers";

import { env } from "./env";

type CookieToSet = { name: string; value: string; options: CookieOptions };
type CookieStore = {
  getAll: () => { name: string; value: string }[];
  setAll: (cookies: CookieToSet[], headers: Record<string, string>) => void;
};

/** Session cookies are HttpOnly: no browser code reads them, so no script can steal them. */
export function supabaseWithCookies(store: CookieStore) {
  const { SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, APP_URL } = env();
  return createServerClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
    cookies: store,
    cookieOptions: { httpOnly: true, sameSite: "lax", secure: APP_URL.startsWith("https:") },
  });
}

/** For Server Components, Server Actions and Route Handlers. */
export async function supabase() {
  const jar = await cookies();
  return supabaseWithCookies({
    getAll: () => jar.getAll(),
    setAll: (updates) => {
      try {
        for (const { name, value, options } of updates) jar.set(name, value, options);
      } catch {
        // Server Components cannot write cookies. proxy.ts refreshes the session instead.
      }
    },
  });
}
