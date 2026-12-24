import { themeCss } from "@studio/design-system/theme";
import { notFound } from "next/navigation";

import { tokensNamed } from "@/components/library";

/** One part of the library as a stylesheet. It holds no client's values. */
export async function GET(
  _: Request,
  { params }: { params: Promise<{ name: string }> },
): Promise<Response> {
  const { name } = await params;
  const tokens = tokensNamed(name) ?? notFound();
  return new Response(themeCss(name, tokens), {
    headers: { "Content-Type": "text/css; charset=utf-8" },
  });
}
