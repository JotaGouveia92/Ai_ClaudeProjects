import { defineConfig } from "vitest/config";

export default defineConfig({
  resolve: {
    alias: {
      "@": new URL("./src", import.meta.url).pathname,
      // The real module throws outside a React server build, which is its whole purpose.
      "server-only": new URL("./tests/server-only.ts", import.meta.url).pathname,
    },
  },
});
