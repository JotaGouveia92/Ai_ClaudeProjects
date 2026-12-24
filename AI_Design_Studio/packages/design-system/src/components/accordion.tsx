import { cn } from "../cn";
import { Icon } from "./icon";

type AccordionProps = {
  items: { title: string; text: string }[];
  /** `large` sets each title as a headline of its own. */
  size?: "regular" | "large";
  className?: string;
};

/** Rows that open one by one. It works without a script, and a search on the page finds the text. */
export function Accordion({ items, size = "regular", className }: AccordionProps) {
  const large = size === "large";
  return (
    <div data-slot="accordion" className={cn("border-b", className)}>
      {items.map((item) => (
        <details key={item.title} className="group border-t">
          <summary
            className={cn(
              "flex cursor-pointer list-none items-center justify-between gap-4 focus-visible:outline-2 [&::-webkit-details-marker]:hidden",
              large ? "py-6 heading text-xl leading-tight" : "py-4 text-lg font-semibold",
            )}
          >
            <span className="min-w-0 break-words">{item.title}</span>
            <Icon name="plus" className="group-open:hidden" />
            <Icon name="minus" className="hidden group-open:block" />
          </summary>
          <p className="max-w-prose pb-6">{item.text}</p>
        </details>
      ))}
    </div>
  );
}
