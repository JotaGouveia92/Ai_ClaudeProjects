import { cva, type VariantProps } from "class-variance-authority";
import type { ComponentProps } from "react";

import { cn } from "../cn";

const tagVariants = cva(
  "inline-flex max-w-full items-center gap-1.5 rounded-button border px-3 py-0.5 text-sm font-medium",
  {
    variants: {
      tone: {
        quiet: "border-transparent bg-muted text-foreground",
        outline: "border-input text-foreground",
        accent: "border-transparent bg-accent text-accent-foreground",
        strong: "border-transparent bg-foreground text-background",
      },
    },
    defaultVariants: { tone: "quiet" },
  },
);

/** A short label that sorts or marks something, such as a kind of product. */
export function Tag({
  className,
  tone,
  ...props
}: ComponentProps<"span"> & VariantProps<typeof tagVariants>) {
  return <span data-slot="tag" className={cn(tagVariants({ tone }), className)} {...props} />;
}
