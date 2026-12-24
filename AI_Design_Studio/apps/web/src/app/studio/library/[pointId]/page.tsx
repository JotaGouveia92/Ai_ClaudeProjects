import type { Metadata, Route } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { library } from "@/components/library";
import { LibraryPage } from "@/components/library-page";
import { Shell } from "@/components/shell";

import { ClientTheme } from "../../[orgId]/[projectId]/client-theme";
import { ViewChoice, viewOf, widths } from "../../[orgId]/[projectId]/view-choice";

export const metadata: Metadata = { title: "Library look" };

/** One ready-made look on a whole sample page. */
export default async function LookPage({
  params,
  searchParams,
}: PageProps<"/studio/library/[pointId]">) {
  const { pointId } = await params;
  const point = library.starting_points.find(({ id }) => id === pointId) ?? notFound();
  const { theme, width } = viewOf(await searchParams);
  return (
    <Shell title={point.name} back={<Link href="/studio/library">Library</Link>}>
      <p className="mb-6 max-w-prose">
        {point.suits} The words only say what belongs in each place.{" "}
        <Link href={`/studio/library/${point.id}/parts` as Route} className="underline">
          See every component and section in this look
        </Link>
      </p>
      <div className="mb-6">
        <ViewChoice theme={theme} width={width} />
      </div>
      <div className={widths[width]}>
        <div className="outline outline-border">
          <ClientTheme base="/studio/library" artifactId={point.id} theme={theme}>
            <LibraryPage point={point} />
          </ClientTheme>
        </div>
      </div>
    </Shell>
  );
}
