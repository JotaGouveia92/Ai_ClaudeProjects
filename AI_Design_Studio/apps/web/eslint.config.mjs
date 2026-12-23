import next from "eslint-config-next/core-web-vitals";
import typescript from "eslint-config-next/typescript";

const config = [
  { ignores: [".next/**", "next-env.d.ts"] },
  ...next,
  ...typescript,
  {
    files: ["src/**/*.{ts,tsx}"],
    ignores: ["src/server/env.ts"],
    rules: {
      "no-restricted-properties": [
        "error",
        { object: "process", property: "env", message: "Read configuration from @/server/env." },
      ],
      "no-restricted-syntax": [
        "error",
        {
          selector: "Literal[value=/NEXT_PUBLIC_/]",
          message: "The browser gets no configuration. Keep it on the server.",
        },
      ],
    },
  },
];

export default config;
