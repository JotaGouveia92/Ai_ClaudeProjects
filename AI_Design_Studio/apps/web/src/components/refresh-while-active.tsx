"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

/** Polls while an agent is working. Event streaming replaces this in phase 2 of the plan. */
export function RefreshWhileActive({ active }: { active: boolean }) {
  const router = useRouter();
  useEffect(() => {
    if (!active) return;
    const timer = setInterval(() => {
      if (document.visibilityState === "visible") router.refresh();
    }, 3000);
    return () => clearInterval(timer);
  }, [active, router]);
  return null;
}
