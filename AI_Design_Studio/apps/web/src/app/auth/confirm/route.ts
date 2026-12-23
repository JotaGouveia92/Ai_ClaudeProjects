import { type NextRequest, NextResponse } from "next/server";

import { env } from "@/server/env";
import { supabase } from "@/server/supabase";

/** Finishes sign-in. The destination is fixed, so the link cannot redirect anywhere else. */
export async function GET(request: NextRequest): Promise<NextResponse> {
  const code = request.nextUrl.searchParams.get("code");
  if (code) {
    const auth = await supabase();
    const { error } = await auth.auth.exchangeCodeForSession(code);
    if (!error) return NextResponse.redirect(new URL("/studio", env().APP_URL));
  }
  return NextResponse.redirect(new URL("/login?error=link", env().APP_URL));
}
