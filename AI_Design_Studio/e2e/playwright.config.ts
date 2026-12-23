import { defineConfig } from "@playwright/test";

/** Started by scripts/e2e.sh, which provides the database, sign-in service and variables. */
const root = new URL("..", import.meta.url).pathname;
/** Stops a server from starting unless every database it would use is the throwaway one. */
const guard = "uv run python scripts/e2e_guard.py &&";
const channel = process.env.PLAYWRIGHT_CHANNEL;

export default defineConfig({
  testDir: "tests",
  timeout: 60_000,
  expect: { timeout: 20_000 },
  forbidOnly: Boolean(process.env.CI),
  reporter: "list",
  use: { baseURL: "http://localhost:3000", ...(channel ? { channel } : {}) },
  webServer: [
    { command: "node e2e/fake-claude.mjs", url: "http://127.0.0.1:9999", env: { PORT: "9999" } },
    {
      command: `${guard} uv run uvicorn --factory studio_api.app:app_from_env --no-access-log --port 8000`,
      url: "http://127.0.0.1:8000/readyz",
    },
    { command: `${guard} uv run studio-worker`, wait: { stdout: /worker_started/ } },
    {
      command: `${guard} pnpm --filter @studio/web start`,
      url: "http://localhost:3000/login",
    },
  ].map((server) => ({ cwd: root, reuseExistingServer: false, ...server })),
});
