import { Button } from "@studio/design-system/components/button";
import type { VisualDirection } from "@studio/schemas";

type Props = { tokens: VisualDirection["tokens"]; button: string };

/** Sizes, corners and buttons, shown at their real size. */
export function TypeAndShape({ tokens, button }: Props) {
  const { text, radius } = tokens;
  const sizes = [
    ["font-heading text-2xl leading-tight font-semibold", "Page title", text.xxl],
    ["font-heading text-xl leading-tight font-semibold", "Section title", text.xl],
    ["text-lg", "Introduction", text.lg],
    ["text-base", "Running text", text.base],
  ] as const;
  const corners = [
    ["rounded-sm", radius.sm],
    ["rounded-md", radius.md],
    ["rounded-lg", radius.lg],
  ] as const;
  return (
    <div className="grid gap-group p-6 @tablet:grid-cols-2">
      <ul className="grid min-w-0 content-start gap-4">
        {sizes.map(([className, name, size]) => (
          <li key={name}>
            <p className={className}>{name}</p>
            <p className="text-sm text-muted-foreground">{size * 16} px</p>
          </li>
        ))}
      </ul>
      <div className="grid min-w-0 content-start gap-group">
        <ul className="flex flex-wrap gap-4">
          {corners.map(([className, size], index) => (
            <li key={className} className="grid gap-2 text-sm text-muted-foreground">
              <span aria-hidden="true" className={`block size-20 border bg-surface ${className}`} />
              {["Small", "Medium", "Large"][index]}, {size} px
            </li>
          ))}
        </ul>
        <div className="flex flex-wrap gap-3">
          <Button>{button}</Button>
          <Button variant="outline">{button}</Button>
        </div>
      </div>
    </div>
  );
}
