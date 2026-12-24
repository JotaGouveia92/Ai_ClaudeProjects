import { cva, type VariantProps } from "class-variance-authority";
import { Slot } from "radix-ui";
import type { ComponentProps } from "react";

import { cn } from "../cn";

const buttonVariants = cva(
  "inline-flex shrink-0 cursor-pointer items-center justify-center gap-2 rounded-button font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 disabled:cursor-not-allowed disabled:opacity-60",
  {
    variants: {
      variant: {
        primary: "bg-primary text-primary-foreground hover:bg-primary/90",
        outline: "border border-input bg-surface text-foreground hover:bg-muted",
        quiet: "border border-transparent bg-muted text-foreground hover:border-input",
        ghost: "text-foreground hover:bg-muted",
        text: "rounded-none text-foreground underline underline-offset-4 hover:decoration-2",
      },
      size: {
        small: "h-8 px-3 text-sm whitespace-nowrap",
        regular: "h-10 px-4 text-sm whitespace-nowrap",
        large: "min-h-12 max-w-full px-6 py-3 text-base",
        /** Holds one icon. Give the button an `aria-label`. */
        icon: "size-10",
      },
    },
    compoundVariants: [{ variant: "text", className: "px-0" }],
    defaultVariants: { variant: "primary", size: "regular" },
  },
);

type ButtonProps = ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & { asChild?: boolean };

export function Button({ className, variant, size, asChild = false, ...props }: ButtonProps) {
  const Component = asChild ? Slot.Root : "button";
  return (
    <Component
      data-slot="button"
      className={cn(buttonVariants({ variant, size }), className)}
      {...props}
    />
  );
}
