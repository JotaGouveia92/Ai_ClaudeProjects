import type { ComponentProps, ReactNode } from "react";

import { cn } from "../cn";
import { Icon } from "./icon";

type ChoiceProps = Omit<ComponentProps<"input">, "type" | "children"> & { children: ReactNode };

const row = "flex min-h-8 cursor-pointer items-start gap-3 py-1 has-disabled:cursor-not-allowed";
const box =
  "peer size-5 cursor-pointer appearance-none border border-input bg-surface checked:border-primary checked:bg-primary focus-visible:outline-2 focus-visible:outline-offset-2 disabled:cursor-not-allowed disabled:opacity-60";

/** The browser's own checkbox underneath, with its words as part of what can be pressed. */
export function Checkbox({ children, className, ...props }: ChoiceProps) {
  return (
    <label className={cn(row, className)}>
      <span className="relative mt-0.5 grid shrink-0">
        <input type="checkbox" className={cn(box, "shape-tick")} {...props} />
        <Icon
          name="check"
          className="pointer-events-none absolute inset-0 hidden p-0.5 text-primary-foreground peer-checked:block"
        />
      </span>
      <span className="min-w-0">{children}</span>
    </label>
  );
}

/** Give every option of one question the same `name`. */
export function Radio({ children, className, ...props }: ChoiceProps) {
  return (
    <label className={cn(row, className)}>
      <span className="relative mt-0.5 grid shrink-0">
        <input type="radio" className={cn(box, "rounded-full")} {...props} />
        <span className="pointer-events-none absolute inset-1.5 hidden rounded-full bg-primary-foreground peer-checked:block" />
      </span>
      <span className="min-w-0">{children}</span>
    </label>
  );
}

type SegmentedProps = {
  /** Says what is being chosen, for people who cannot see the options side by side. */
  legend: string;
  name: string;
  options: { value: string; label: string }[];
  defaultValue: string;
  className?: string;
};

/** One choice among a few short ones, all in view. */
export function Segmented({ legend, name, options, defaultValue, className }: SegmentedProps) {
  return (
    <fieldset className={cn("inline-grid max-w-full content-center", className)}>
      <legend className="sr-only">{legend}</legend>
      <div className="flex flex-wrap gap-1 rounded-button border border-input p-1">
        {options.map(({ value, label }) => (
          <label
            key={value}
            className="cursor-pointer rounded-button px-4 py-1.5 text-sm font-medium has-checked:bg-primary has-checked:text-primary-foreground has-focus-visible:outline-2 has-focus-visible:outline-offset-2"
          >
            <input
              type="radio"
              className="sr-only"
              {...{ name, value }}
              defaultChecked={value === defaultValue}
            />
            {label}
          </label>
        ))}
      </div>
    </fieldset>
  );
}

/** A value within a range, such as a budget. `output` writes the value beside its name. */
export function Slider({
  id,
  label,
  output,
  className,
  ...props
}: Omit<ComponentProps<"input">, "type"> & { id: string; label: string; output?: string }) {
  return (
    <div className={cn("grid gap-1", className)}>
      <div className="flex justify-between gap-4 text-sm">
        <label htmlFor={id} className="font-medium">
          {label}
        </label>
        {output ? <output htmlFor={id}>{output}</output> : null}
      </div>
      <input id={id} type="range" className="h-8 w-full cursor-pointer accent-primary" {...props} />
    </div>
  );
}
