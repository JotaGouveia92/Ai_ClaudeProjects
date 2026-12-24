import type { ComponentProps } from "react";

import { cn } from "../cn";

/** Drawn on a 20 by 20 grid with one line width, so they sit well beside each other. */
const shapes = {
  arrow: "M3 10h14M11 4l6 6-6 6",
  check: "M4 10.5 8 14.5 16 5.5",
  chevron: "M4 7.5 10 13.5 16 7.5",
  close: "M5 5 15 15M15 5 5 15",
  minus: "M4 10H16",
  plus: "M10 4V16M4 10H16",
  search: "M13 13l4 4M8.5 14a5.5 5.5 0 1 0 0-11 5.5 5.5 0 0 0 0 11Z",
} as const;

export type IconName = keyof typeof shapes;

/** Always beside words or inside something with a name of its own, so it says nothing itself. */
export function Icon({ name, className, ...props }: ComponentProps<"svg"> & { name: IconName }) {
  return (
    <svg
      viewBox="0 0 20 20"
      aria-hidden="true"
      className={cn("size-5 shrink-0 fill-none stroke-current", className)}
      strokeWidth="1.75"
      {...props}
    >
      <path d={shapes[name]} />
    </svg>
  );
}
