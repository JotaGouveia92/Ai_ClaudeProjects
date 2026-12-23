/** Fails the build when anything secret-shaped reaches the files a browser downloads. */
import { readdirSync, readFileSync } from "node:fs";

const forbidden = [
  /sk-ant-[\w-]{4,}/,
  /sb_secret_[\w-]{4,}/,
  /postgres(?:ql)?:\/\/[^\s"'`]+/,
  /ANTHROPIC_API_KEY|SUPABASE_SECRET_KEY|SUPABASE_PUBLISHABLE_KEY|DATABASE_URL|STUDIO_API_URL/,
  /-----BEGIN [A-Z ]*PRIVATE KEY-----/,
];
const root = new URL("../.next/static/", import.meta.url);
let scanned = 0;
const problems = [];
for (const entry of readdirSync(root, { recursive: true, withFileTypes: true })) {
  if (!entry.isFile() || !/\.(js|css|map|json|html)$/.test(entry.name)) continue;
  const path = `${entry.parentPath}/${entry.name}`;
  const text = readFileSync(path, "utf8");
  scanned += 1;
  // Report where, never what.
  for (const pattern of forbidden)
    if (pattern.test(text)) problems.push(`${path} matches ${pattern}`);
}
if (scanned === 0) problems.push("no client files found, so nothing was checked");
if (problems.length > 0) {
  console.error(problems.join("\n"));
  process.exit(1);
}
console.log(`Client bundle check: ${scanned} files, no secrets`);
