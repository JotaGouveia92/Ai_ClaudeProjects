import "server-only";

import type { paths, Problem } from "@studio/schemas";
import { notFound, redirect } from "next/navigation";
import createClient from "openapi-fetch";

import { env } from "./env";
import { supabase } from "./supabase";

/** Typed client for the studio API, acting as the signed-in person. */
export async function api() {
  const auth = await supabase();
  // Verify the cookie before trusting it. The API verifies the token again.
  const { data: verified } = await auth.auth.getClaims();
  const { data } = await auth.auth.getSession();
  if (!verified || !data.session) redirect("/login");
  return createClient<paths>({
    baseUrl: env().STUDIO_API_URL,
    headers: { Authorization: `Bearer ${data.session.access_token}` },
    cache: "no-store",
  });
}

type Result<T> = { data?: T; error?: Problem; response: Response };

/** Unwrap a read. Missing and forbidden both look like "not found" to the visitor. */
export async function read<T>(pending: Promise<Result<T>>): Promise<T> {
  const { data, error, response } = await pending;
  if (response.status === 401) redirect("/login");
  if (response.status === 404) notFound();
  if (error || data === undefined) throw new Error(`Studio API answered ${response.status}`);
  return data;
}

export type ActionState = { error?: string };

/** Unwrap a write into something a form can show. */
export async function write<T>(
  pending: Promise<Result<T>>,
): Promise<{ data: T; error?: never } | { data?: never; error: string }> {
  try {
    const { data, error, response } = await pending;
    if (response.status === 401) redirect("/login");
    if (error || data === undefined) {
      return { error: error?.detail ?? "That did not work. Try again." };
    }
    return { data };
  } catch (cause) {
    if (cause instanceof TypeError)
      return { error: "The studio service is unavailable. Try again." };
    throw cause;
  }
}
