import { randomUUID } from "node:crypto";

import { type Browser, expect, type Page, test } from "@playwright/test";

const inbox = `${process.env.E2E_INBOX_URL}/api/v1`;

async function signInLink(email: string): Promise<string> {
  let link: string | undefined;
  await expect(async () => {
    const found = await (await fetch(`${inbox}/search?query=to:${email}`)).json();
    const mail = await (await fetch(`${inbox}/message/${found.messages[0].ID}`)).json();
    link = mail.Text.match(/https?:\/\/[^\s)]+/)?.[0];
    expect(link).toBeTruthy();
  }).toPass({ timeout: 15_000 });
  return link!;
}

async function signIn(browser: Browser): Promise<Page> {
  const page = await (await browser.newContext()).newPage();
  const email = `${randomUUID()}@example.com`;
  await page.goto("/");
  await page.getByLabel("Email").fill(email);
  await page.getByRole("button", { name: "Send sign-in link" }).click();
  await expect(page.getByText("for a sign-in link")).toBeVisible();
  await page.goto(await signInLink(email));
  await expect(page.getByRole("heading", { name: "Your organizations" })).toBeVisible();
  return page;
}

async function createProject(page: Page): Promise<string> {
  await page.getByLabel("Name").fill(`Studio ${randomUUID().slice(0, 8)}`);
  await page.getByRole("button", { name: "Create organization" }).click();
  await expect(page.getByRole("heading", { name: "New project" })).toBeVisible();
  await page.getByLabel("Name").fill("Site");
  await page.getByRole("button", { name: "Create project" }).click();
  await expect(page.getByRole("heading", { name: "Tell us about the business" })).toBeVisible();
  return page.url();
}

async function submitBrief(page: Page, business: string): Promise<void> {
  await page.getByLabel("Business name").fill(business);
  await page.getByLabel("What it does").fill("A family bakery in Porto that sells sourdough");
  await page.getByLabel("What the page should achieve").fill("Get people to order online");
  await page.getByRole("button", { name: "Write the brief" }).click();
}

test("a brief is drafted, revised and approved, and stays private", async ({ browser }) => {
  const page = await signIn(browser);
  const project = await createProject(page);
  await submitBrief(page, "Padaria Sol");
  await expect(page.getByRole("heading", { name: "Creative brief, version 1" })).toBeVisible();

  await page.getByLabel("What should change").fill("Mention that it is family-run");
  await page.getByRole("button", { name: "Request a new version" }).click();
  await expect(page.getByText("Feedback: Mention that it is family-run")).toBeVisible();

  await page.getByRole("button", { name: "Approve version 2" }).click();
  await expect(page.getByText("Brief approved")).toBeVisible();

  const outsider = await signIn(browser);
  expect((await outsider.goto(project))?.status()).toBe(404);
});

test("with two briefs in one project, each button approves the version above it", async ({
  browser,
}) => {
  const page = await signIn(browser);
  const project = await createProject(page);
  const otherTab = await page.context().newPage();
  await otherTab.goto(project);
  await submitBrief(page, "First");
  await expect(page.getByRole("button", { name: "Approve version 1" })).toBeVisible();
  await submitBrief(otherTab, "Second");
  await expect(otherTab.getByRole("button", { name: "Approve version 2" })).toBeVisible();

  // The older run now produces the newest version.
  await page.reload();
  const first = page.locator("article", { hasText: "Draft for First" }).locator("..");
  await first.getByLabel("What should change").fill("Again");
  await first.getByRole("button", { name: "Request a new version" }).click();
  await expect(first.getByRole("button", { name: "Approve version 3" })).toBeVisible();

  const second = page.locator("article", { hasText: "Draft for Second" }).locator("..");
  await second.getByRole("button", { name: "Approve version 2" }).click();
  await expect(page.getByRole("button", { name: "Approve version 2" })).toBeHidden();
  await expect(page.getByRole("button", { name: "Approve version 3" })).toBeVisible();
  await expect(page.getByText("Draft for First")).toBeVisible();
});
