import { type NextRequest, NextResponse } from "next/server";

import { contentSecurityPolicy } from "@/server/csp";
import { supabaseWithCookies } from "@/server/supabase";

/** Refreshes the session, keeps signed-out visitors out, and sets the content security policy. */
export async function proxy(request: NextRequest): Promise<NextResponse> {
  const nonce = btoa(crypto.randomUUID());
  // `next dev` needs eval and inline styles. This is the one build-time constant read here.
  // eslint-disable-next-line no-restricted-properties
  const policy = contentSecurityPolicy(nonce, process.env.NODE_ENV === "development");
  const updates: Parameters<Parameters<typeof supabaseWithCookies>[0]["setAll"]>[0] = [];

  const auth = supabaseWithCookies({
    getAll: () => request.cookies.getAll(),
    setAll: (cookies) => {
      updates.push(...cookies);
      for (const { name, value } of cookies) request.cookies.set(name, value);
    },
  });
  const { data } = await auth.auth.getClaims();

  const path = request.nextUrl.pathname;
  const isPublic = path === "/login" || path.startsWith("/auth/");
  let response: NextResponse;
  if (!data && !isPublic) {
    response = NextResponse.redirect(new URL("/login", request.url));
  } else {
    const headers = new Headers(request.headers);
    // Next.js reads the nonce from this header and adds it to its own scripts.
    headers.set("Content-Security-Policy", policy);
    response = NextResponse.next({ request: { headers } });
  }
  for (const { name, value, options } of updates) response.cookies.set(name, value, options);
  response.headers.set("Content-Security-Policy", policy);
  response.headers.set("Cache-Control", "private, no-store");
  return response;
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico|icon.svg).*)"],
};
