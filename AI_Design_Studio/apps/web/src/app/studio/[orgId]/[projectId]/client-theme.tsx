import type { ReactNode } from "react";

type Props = {
  /** The project's own page address, which the stylesheet lives under. */
  base: string;
  artifactId: string;
  theme: "light" | "dark";
  children: ReactNode;
};

/** Everything inside uses the client's values. Everything outside keeps the studio's. */
export function ClientTheme({ base, artifactId, theme, children }: Props) {
  return (
    <>
      <link rel="stylesheet" href={`${base}/theme/${artifactId}`} precedence="client" />
      <div
        data-client-theme={artifactId}
        data-theme={theme}
        className="@container bg-background font-sans text-base text-foreground"
      >
        {children}
      </div>
    </>
  );
}
