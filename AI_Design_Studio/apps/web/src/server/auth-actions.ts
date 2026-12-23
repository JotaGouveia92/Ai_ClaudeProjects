"use server";

import { redirect } from "next/navigation";
import { z } from "zod";

import type { ActionState } from "./api";
import { env } from "./env";
import { supabase } from "./supabase";

export type SignInState = ActionState & { sentTo?: string };

export async function requestSignInLink(_: SignInState, form: FormData): Promise<SignInState> {
  const email = z.email().safeParse(form.get("email"));
  if (!email.success) return { error: "Enter an email address like name@company.com" };
  const auth = await supabase();
  const { error } = await auth.auth.signInWithOtp({
    email: email.data,
    options: { emailRedirectTo: `${env().APP_URL}/auth/confirm` },
  });
  // The same answer whether or not the account exists, so addresses cannot be probed.
  if (error && error.status === 429) return { error: "Too many attempts. Wait a minute." };
  if (error && (error.status ?? 500) >= 500) return { error: "Sign-in is unavailable. Try again." };
  return { sentTo: email.data };
}

export async function signOut(): Promise<void> {
  const auth = await supabase();
  await auth.auth.signOut({ scope: "local" });
  redirect("/login");
}
