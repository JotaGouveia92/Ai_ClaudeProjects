import type { PageCopy, VisualDirection } from "@studio/schemas";

type Tokens = VisualDirection["tokens"];

const families: Record<Tokens["body_font"], string> = {
  instrument_sans: '"Instrument Sans Variable", system-ui, sans-serif',
  system_sans: "system-ui, sans-serif",
  system_serif: "ui-serif, Georgia, serif",
};
const WIDTH = 640;
const MARGIN = 40;
const REM = 16;

type TextProps = {
  y: number;
  height: number;
  size: number;
  font: string;
  color: string;
  inset?: number;
  className: string;
  children: string;
};

function Text({ y, height, size, font, color, inset = 0, className, children }: TextProps) {
  const x = MARGIN + inset;
  return (
    <g color={color} fontFamily={font} fontSize={size * REM}>
      <foreignObject x={x} y={y} width={WIDTH - 2 * x} height={height}>
        <div className={className}>{children}</div>
      </foreignObject>
    </g>
  );
}

/**
 * The approved words in the proposed look. The project's own values are drawn as SVG attributes,
 * which leaves the studio's design system and its content security policy untouched.
 */
export function DirectionSample(props: {
  tokens: Tokens;
  theme: "light" | "dark";
  copy: PageCopy;
}) {
  const { tokens, theme, copy } = props;
  const colors = tokens[theme];
  const heading = families[tokens.heading_font];
  const body = families[tokens.body_font];
  const [opening, next = opening] = copy.sections;
  if (!opening || !next) return null;
  const label = copy.sections.find((section) => section.button)?.button ?? "";

  const headline = tokens.text.xxl * REM * 3.4;
  const lead = tokens.text.lg * REM * 4.6;
  const bodyTop = 56 + headline + 12;
  const buttonTop = bodyTop + lead + 12;
  const cardTop = buttonTop + 84;
  const title = tokens.text.xl * REM * 1.4;
  const cardHeight = title + tokens.text.base * REM * 4.6 + 48;
  const buttonWidth = Math.min(WIDTH - 2 * MARGIN, label.length * tokens.text.base * 10 + 56);
  return (
    <figure className="grid content-start gap-2">
      <figcaption className="text-sm text-muted-foreground">
        {theme === "light" ? "Light theme" : "Dark theme"}
      </figcaption>
      <svg viewBox={`0 0 ${WIDTH} ${cardTop + cardHeight + MARGIN}`} className="w-full border">
        <rect width="100%" height="100%" fill={colors.background} />
        <Text
          {...{ y: 24, height: 28, size: 0.875, font: body, color: colors.muted_foreground }}
          className="truncate"
        >
          {copy.page_title}
        </Text>
        <Text
          {...{ y: 56, height: headline, size: tokens.text.xxl, font: heading }}
          color={colors.foreground}
          className="flex h-full items-end leading-tight font-semibold"
        >
          {opening.headline}
        </Text>
        <Text
          {...{ y: bodyTop, height: lead, size: tokens.text.lg, font: body }}
          color={colors.muted_foreground}
          className="line-clamp-3 leading-normal"
        >
          {opening.body}
        </Text>
        <rect
          {...{ x: MARGIN, y: buttonTop, width: buttonWidth, height: 48, rx: tokens.radius.md }}
          fill={colors.primary}
        />
        <g color={colors.primary_foreground} fontFamily={body} fontSize={tokens.text.base * REM}>
          <foreignObject x={MARGIN} y={buttonTop} width={buttonWidth} height={48}>
            <div className="grid h-full place-items-center font-semibold">{label}</div>
          </foreignObject>
        </g>
        <rect
          {...{ x: MARGIN, y: cardTop, width: WIDTH - 2 * MARGIN, height: cardHeight }}
          rx={tokens.radius.lg}
          fill={colors.surface}
          stroke={colors.border}
        />
        <Text
          {...{ y: cardTop + 20, height: title, size: tokens.text.xl, font: heading, inset: 24 }}
          color={colors.foreground}
          className="truncate font-semibold"
        >
          {next.headline}
        </Text>
        <Text
          {...{ y: cardTop + 24 + title, height: cardHeight - title - 36, inset: 24 }}
          {...{ size: tokens.text.base, font: body, color: colors.foreground }}
          className="line-clamp-3 leading-normal"
        >
          {next.body}
        </Text>
      </svg>
    </figure>
  );
}

export function Swatch({ color }: { color: string }) {
  return (
    <svg viewBox="0 0 48 32" aria-hidden="true" className="h-8 w-12 shrink-0 rounded-sm border">
      <rect width="100%" height="100%" fill={color} />
    </svg>
  );
}
