import { Status } from "@studio/design-system/components/status";

import type { projectView } from "@/components/project-view";

const states = {
  upcoming: ["neutral", "Not started"],
  working: ["neutral", "In progress"],
  review: ["attention", "Your turn"],
  approved: ["success", "Approved"],
  outdated: ["danger", "Out of date"],
} as const;

export function StageBar({ stages }: { stages: ReturnType<typeof projectView>["stages"] }) {
  const current = stages.find(({ state }) => state === "review" || state === "working");
  return (
    <ol
      aria-label="Stages"
      className="mb-10 grid gap-px overflow-hidden rounded-lg sm:grid-cols-2 md:grid-cols-3"
    >
      {stages.map(({ stage, state }, index) => {
        const [tone, label] = states[state];
        return (
          <li
            key={stage.kind}
            aria-current={stage === current?.stage ? "step" : undefined}
            className="grid content-start justify-items-start gap-2 bg-surface p-4"
          >
            <span className="font-semibold">
              {index + 1}. {stage.title}
            </span>
            <span className="text-sm text-muted-foreground">By the {stage.role}</span>
            <Status tone={tone}>{label}</Status>
          </li>
        );
      })}
    </ol>
  );
}
