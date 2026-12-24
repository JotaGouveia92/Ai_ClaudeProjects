import type { ReactNode } from "react";

import { cn } from "../cn";

/** The template's drawings. They take the client's colours and mean nothing on their own. */
const drawings = {
  arcs: () =>
    [290, 246, 202, 158, 114, 70, 26].map((radius, index) => (
      <circle
        key={radius}
        cx="300"
        cy="600"
        r={radius * 2}
        className={index % 2 ? "fill-background" : "fill-motif"}
      />
    )),
  blocks: () => (
    <g className="fill-motif">
      <path d="M0 0h200v200H0zM400 0a200 200 0 0 1 0 200zM200 200h200a200 200 0 0 1-200 200zM400 400h200v200H400zM0 600V400a200 200 0 0 1 200 200z" />
      <circle cx="500" cy="300" r="100" />
      <circle cx="100" cy="300" r="50" />
      <circle cx="300" cy="545" r="100" />
      <path d="M200 0l100 200L400 0z" />
    </g>
  ),
  leaves: () => (
    <g className="fill-motif">
      {[0, 1, 2].flatMap((column) =>
        [0, 1, 2].map((row) => (
          <path
            key={`${column}${row}`}
            transform={`translate(${column * 200} ${row * 200})${(column + row) % 2 ? " translate(200 0) scale(-1 1)" : ""}`}
            d="M12 188C12 80 80 12 188 12c0 108-68 176-176 176Z"
          />
        )),
      )}
    </g>
  ),
  routes: () => (
    <g fill="none" strokeWidth="18" strokeLinejoin="round">
      <path
        className="stroke-foreground opacity-40"
        d="M90 0v150l130 130v320M470 0v220L340 350v250"
      />
      <path className="stroke-foreground" d="M0 520h170l150-150h130l150 150" />
      <path className="stroke-motif" d="M0 400h110l170-170h140L520 130h80" />
      <g className="fill-background stroke-foreground" strokeWidth="10">
        <circle cx="110" cy="400" r="20" />
        <circle cx="280" cy="230" r="20" />
        <circle cx="520" cy="130" r="20" />
        <circle cx="320" cy="370" r="20" />
      </g>
    </g>
  ),
  stripes: () => (
    <path
      className="fill-motif"
      d={[-3, -2, -1, 0, 1, 2, 3, 4, 5].map((n) => `M${n * 100} 600l300-600h50l-300 600z`).join("")}
    />
  ),
  waves: () => (
    <g className="stroke-motif" fill="none" strokeWidth="24">
      {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((row) => (
        <path
          key={row}
          d={`M-75 ${row * 75}q37.5-50 75 0t75 0t75 0t75 0t75 0t75 0t75 0t75 0t75 0t75 0`}
        />
      ))}
    </g>
  ),
  wheel: () => (
    <g className="stroke-motif" fill="none">
      <circle cx="300" cy="300" r="265" strokeWidth="44" />
      <circle cx="300" cy="300" r="220" strokeWidth="6" />
      <path
        strokeWidth="5"
        d={Array.from({ length: 18 }, (_, n) => {
          const at = (radius: number, turn: number) =>
            `${(300 + radius * Math.cos(turn)).toFixed(1)} ${(300 + radius * Math.sin(turn)).toFixed(1)}`;
          return `M${at(30, (n * Math.PI) / 9 + 1)}L${at(220, (n * Math.PI) / 9)}`;
        }).join("")}
      />
      <circle cx="300" cy="300" r="34" className="fill-motif" />
    </g>
  ),
} satisfies Record<string, () => ReactNode>;

const vessels = [
  "M245 100h110v95c100 50 145 130 145 205 0 95-75 140-200 140s-200-45-200-140c0-75 45-155 145-205Z",
  "M90 190h420c0 160-70 260-150 285v45H240v-45C160 450 90 350 90 190Z",
  "M130 150h270v70c115-14 145 55 130 135-14 86-86 122-145 115-20 50-60 70-105 70s-150-20-150-160Zm270 135v115c45 6 72-14 75-60 3-40-20-66-75-55Z",
  "M300 60a240 240 0 1 0 0 480 240 240 0 0 0 0-480Zm0 78a162 162 0 1 1 0 324 162 162 0 0 1 0-324Z",
];

export type MotifName = keyof typeof drawings | "vessels" | "letter";

type Props = {
  name: MotifName;
  /** Shows another piece of the same drawing, so that neighbours differ. */
  variant?: number;
  letter?: string | undefined;
  /** Shows the whole drawing instead of filling the space with it. */
  whole?: boolean;
  className?: string;
};

const views = ["0 0 600 600", "300 0 300 300", "0 300 300 300", "150 150 300 300"];

export function Motif({ name, variant = 0, letter = "&", whole = false, className }: Props) {
  const one = variant % 4;
  const single = name === "vessels" || name === "letter";
  return (
    <svg
      aria-hidden="true"
      viewBox={single ? views[0] : views[one]}
      preserveAspectRatio={single || whole ? "xMidYMid meet" : "xMidYMid slice"}
      className={cn("block size-full", className)}
    >
      {name === "vessels" ? (
        <path className="fill-motif" fillRule="evenodd" d={vessels[one]} />
      ) : name === "letter" ? (
        <text
          x="300"
          y="545"
          fontSize="760"
          textAnchor="middle"
          className="fill-motif font-heading"
        >
          {letter}
        </text>
      ) : (
        drawings[name]()
      )}
    </svg>
  );
}
