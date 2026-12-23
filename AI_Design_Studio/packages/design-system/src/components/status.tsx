import { cva, type VariantProps } from "class-variance-authority";
import type { ComponentProps } from "react";

import { cn } from "../cn";

const statusVariants = cva(
  "inline-flex items-center rounded-sm px-2 py-0.5 text-sm font-medium whitespace-nowrap",
  {
    variants: {
      tone: {
        neutral: "bg-muted text-muted-foreground",
        attention: "bg-attention text-attention-foreground",
        success: "border border-success text-success",
        danger: "border border-destructive text-destructive",
      },
    },
    defaultVariants: { tone: "neutral" },
  },
);

type StatusProps = ComponentProps<"span"> & VariantProps<typeof statusVariants>;

export function Status({ className, tone, ...props }: StatusProps) {
  return <span data-slot="status" className={cn(statusVariants({ tone }), className)} {...props} />;
}
