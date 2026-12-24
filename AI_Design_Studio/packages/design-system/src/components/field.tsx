import type { ComponentProps, ReactNode } from "react";

import { cn } from "../cn";
import { Icon } from "./icon";

const control =
  "w-full rounded-md border border-input bg-surface px-3 text-base text-foreground placeholder:text-muted-foreground focus-visible:outline-2 focus-visible:outline-offset-1 aria-invalid:border-destructive";

export function Input({ className, ...props }: ComponentProps<"input">) {
  return <input data-slot="input" className={cn(control, "h-10", className)} {...props} />;
}

export function Textarea({ className, ...props }: ComponentProps<"textarea">) {
  return (
    <textarea
      data-slot="textarea"
      className={cn(control, "field-sizing-content min-h-24 py-2", className)}
      {...props}
    />
  );
}

/** The browser's own list, which every phone and screen reader already knows how to open. */
export function Select({ className, ...props }: ComponentProps<"select">) {
  return (
    <span className="relative grid">
      <select
        data-slot="select"
        className={cn(control, "h-10 cursor-pointer appearance-none pr-10", className)}
        {...props}
      />
      <Icon
        name="chevron"
        className="pointer-events-none absolute top-2.5 right-3 text-muted-foreground"
      />
    </span>
  );
}

/** `label` is read out, since the magnifying glass takes the place of visible words. */
export function SearchField({
  label,
  className,
  ...props
}: Omit<ComponentProps<"input">, "type"> & { label: string }) {
  return (
    <span className="relative grid">
      <input
        type="search"
        data-slot="search"
        aria-label={label}
        className={cn(control, "h-12 rounded-button pl-11", className)}
        {...props}
      />
      <Icon
        name="search"
        className="pointer-events-none absolute top-3.5 left-4 text-muted-foreground"
      />
    </span>
  );
}

type FieldProps = { id: string; label: string; hint?: string; children: ReactNode };

/** Label, optional hint and control. The control needs `id` and `aria-describedby={`${id}-hint`}`. */
export function Field({ id, label, hint, children }: FieldProps) {
  return (
    <div className="grid content-start gap-1.5">
      <label htmlFor={id} className="text-sm font-medium">
        {label}
      </label>
      {children}
      {hint ? (
        <p id={`${id}-hint`} className="text-sm text-muted-foreground">
          {hint}
        </p>
      ) : null}
    </div>
  );
}
