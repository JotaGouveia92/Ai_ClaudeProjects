import { Button } from "@studio/design-system/components/button";
import Link from "next/link";

export default function NotFound() {
  return (
    <main className="mx-auto grid max-w-form gap-4 px-4 py-24">
      <h1 className="text-xl font-semibold">We could not find that page</h1>
      <p>It may have moved, or it may belong to an organization you are not a member of.</p>
      <Button asChild className="justify-self-start">
        <Link href="/studio">Back to your organizations</Link>
      </Button>
    </main>
  );
}
