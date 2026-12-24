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

async function submitBrief(
  page: Page,
  business: string,
  language = "en",
  look = "",
): Promise<void> {
  await page.getByLabel("Business name").fill(business);
  await page.getByLabel("What it does").fill("A family bakery in Porto that sells sourdough");
  await page.getByLabel("What the page should achieve").fill("Get people to order online");
  await page.getByLabel("Deadline").fill("March");
  await page.getByLabel("Out of scope").fill("Home delivery");
  await page.getByLabel("How bold the page should be").selectOption(look);
  await page.getByLabel("Page language").selectOption(language);
  await page.getByRole("button", { name: "Write the brief" }).click();
}

async function addMaterial(page: Page, label: string, content: string): Promise<void> {
  await page.getByLabel("What it is").fill(label);
  await page.getByLabel("Text", { exact: true }).fill(content);
  await page.getByRole("button", { name: "Add material" }).click();
  await expect(page.getByText(label, { exact: true }).first()).toBeVisible();
}

/** The frames that hold a client's look, in both themes and three widths: nothing is cut off. */
async function checkWidths(page: Page): Promise<void> {
  const frames = page.locator("[data-client-theme]");
  const background = (e: Element) => getComputedStyle(e).backgroundColor;
  const studio = await page.locator("body").evaluate(background);
  for (const theme of ["Light", "Dark"]) {
    await page.getByRole("link", { name: theme, exact: true }).click();
    await expect(frames.first()).toHaveAttribute("data-theme", theme.toLowerCase());
    for (const width of ["Phone", "Tablet", "Desktop"]) {
      const choice = page.getByRole("link", { name: width, exact: true });
      await choice.click();
      await expect(choice).toHaveAttribute("aria-current", "true");
      const cut = await frames.evaluateAll((all) =>
        all.flatMap((frame) =>
          [frame, ...frame.querySelectorAll("*")]
            .filter((e) => e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0)
            .map((e) => `${e.tagName} ${e.textContent?.slice(0, 40)}`),
        ),
      );
      expect(cut, `${theme} ${width}`).toEqual([]);
    }
    expect(await frames.first().evaluate(background)).not.toBe(studio);
    expect(await page.locator("body").evaluate(background)).toBe(studio);
  }
}

/** The whole page: approved words, every width, and links that stay on it. */
async function checkPreview(page: Page, copy: string): Promise<void> {
  await page.getByRole("link", { name: "Preview on phone, tablet and desktop" }).click();
  await expect(page.getByRole("heading", { name: "Page preview", level: 1 })).toBeVisible();
  const frame = page.locator("[data-client-theme]");
  await expect(frame).toHaveCount(1);
  await expect(frame.getByRole("heading", { name: "Padaria Sol" })).toBeVisible();
  await expect(frame.getByText(copy)).toBeVisible();
  await checkWidths(page);
  const lost = await frame.evaluate((e) =>
    [...e.querySelectorAll("a")]
      .map((a) => a.getAttribute("href")!)
      .filter((href) => !href.startsWith("#") || !document.getElementById(href.slice(1))),
  );
  expect(lost).toEqual([]);
}

/** Every section of the template, with all of it usable by keyboard. */
async function checkDesignSystem(page: Page): Promise<void> {
  await page.getByRole("link", { name: "See every section of the design system" }).click();
  await expect(page.getByRole("heading", { name: "Design system", level: 1 })).toBeVisible();
  const frames = page.locator("[data-client-theme]");
  await expect(frames).toHaveCount(38);

  await checkWidths(page);

  // Start on the link before the first section, so that every focus below comes from the keyboard.
  await page.getByRole("navigation", { name: "Sections" }).getByRole("link").last().focus();
  const controls = await frames.locator("a, button, summary").count();
  const seen = new Set<string>();
  for (let step = 0; step < controls + 40; step++) {
    const state = await page.evaluate(() => {
      const e = document.activeElement!;
      const inside = e.closest("[data-client-theme]") !== null;
      const all = [...document.querySelectorAll("a, button, summary")];
      return { inside, id: all.indexOf(e), outline: getComputedStyle(e).outlineStyle };
    });
    if (state.inside) {
      expect(state.outline, `focus is visible on control ${state.id}`).not.toBe("none");
      seen.add(String(state.id));
    }
    await page.keyboard.press("Tab");
  }
  expect(seen.size, "every control is reached, going round the page once").toBe(controls);
}

const languages = [
  {
    code: "en",
    look: "calm",
    type: "Calm: quiet colours",
    deadline: "Deadline given by the client: March",
    pending: "Change requested and not handled by the local provider: ",
    section: "Common questions",
    copy: "You are in the right place.",
    concept: "one strong colour always means the same thing",
  },
  {
    code: "pt-PT",
    look: "bold",
    type: "Bold: headlines as wide",
    deadline: "Prazo indicado pelo cliente: March",
    pending: "Alteração pedida e não tratada pelo simulador local: ",
    section: "Perguntas frequentes",
    copy: "Está no sítio certo.",
    concept: "uma só cor forte quer dizer sempre o mesmo",
  },
];

for (const { code, look, type, deadline, pending, section, copy, concept } of languages) {
  test(`every stage is approved one by one (${code})`, async ({ browser }) => {
    const page = await signIn(browser);
    const project = await createProject(page);
    const stages = page.getByRole("list", { name: "Stages" }).getByRole("listitem");
    await addMaterial(page, "Interview", "I queue every Saturday.\nI would order the day before.");

    await submitBrief(page, "Padaria Sol", code, look);
    await expect(page.getByRole("heading", { name: "Creative brief, version 1" })).toBeVisible();
    await expect(page.getByText("Simulated content")).toBeVisible();
    await expect(page.getByText(deadline)).toBeVisible();
    await expect(stages).toContainText(["Your turn", ...Array(5).fill("Not started")]);
    await page.getByRole("button", { name: "Approve brief version 1" }).click();

    await expect(page.getByRole("heading", { name: "Research, version 1" })).toBeVisible();
    await expect(page.getByText("“I queue every Saturday.”")).toBeVisible();
    await expect(stages).toContainText(["Approved", "Your turn", ...Array(4).fill("Not started")]);
    await page.getByLabel("What should change").fill("Look at mornings too");
    await page.getByRole("button", { name: "Request a new version" }).click();
    await expect(page.getByRole("heading", { name: "Research, version 2" })).toBeVisible();
    await expect(page.getByText(`${pending}Look at mornings too`)).toBeVisible();
    await page.getByRole("button", { name: "Approve research version 2" }).click();

    await expect(page.getByRole("heading", { name: "Page plan, version 1" })).toBeVisible();
    await expect(page.getByText("Made from brief version 1 and research version 2.")).toBeVisible();
    await expect(page.getByRole("article").getByText(section).first()).toBeVisible();
    await page.getByRole("button", { name: "Approve page plan version 1" }).click();

    await expect(page.getByRole("heading", { name: "Page copy, version 1" })).toBeVisible();
    await expect(page.getByRole("article").getByText(copy).first()).toBeVisible();
    await page.getByRole("button", { name: "Approve page copy version 1" }).click();

    await expect(page.getByRole("heading", { name: "Visual direction, version 1" })).toBeVisible();
    await expect(page.getByRole("article").getByText(concept)).toBeVisible();
    await expect(page.getByRole("article").getByText(type)).toBeVisible();
    // The sample shows the approved words in both themes.
    await expect(page.locator("figure").getByText(copy)).toHaveCount(2);
    await page.getByRole("button", { name: "Approve visual direction version 1" }).click();

    await expect(page.getByRole("heading", { name: "Page layout, version 1" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Approve page layout version 1" })).toBeVisible();
    await checkPreview(page, copy);
    const preview = page.url();
    await page.goto(project);
    await page.getByRole("button", { name: "Approve page layout version 1" }).click();
    await expect(page.getByText("Page layout approved")).toBeVisible();
    await expect(stages).toContainText(Array(6).fill("Approved"));
    await expect(page.getByRole("button", { name: "Write the brief" })).toBeHidden();
    await expect(page.getByRole("button", { name: "Add material" })).toBeHidden();

    await page.locator("summary", { hasText: "Visual direction, version 1" }).click();
    await checkDesignSystem(page);

    const outsider = await signIn(browser);
    const theme = page.url().replace("design-system", "theme");
    for (const address of [project, preview, page.url(), theme]) {
      expect((await page.request.get(address)).status()).toBe(200);
      expect((await outsider.request.get(address)).status()).toBe(404);
    }
  });
}

test("the library shows every look, and each one on a whole page", async ({ browser }) => {
  const page = await signIn(browser);
  await page.getByRole("link", { name: "Library", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Library", level: 1 })).toBeVisible();
  // Sixteen looks, eight font pairings and four component styles.
  const frames = page.locator("[data-client-theme]");
  await expect(frames).toHaveCount(28);
  const fonts = await frames.evaluateAll((all) =>
    all.map((e) => getComputedStyle(e.querySelector(".heading")!).fontFamily),
  );
  expect(new Set(fonts).size).toBe(8);
  await page.getByRole("link", { name: "Trade, bold" }).click();
  await expect(page.getByRole("heading", { name: "Trade, bold", level: 1 })).toBeVisible();
  await checkWidths(page);
  await page.getByRole("link", { name: "See every component and section in this look" }).click();
  await expect(page.getByRole("heading", { name: "Components", level: 2 })).toBeVisible();
  await expect(page.getByText("frame", { exact: true })).toBeVisible();
  await page.getByText("Another question?").click();
  expect((await page.request.get("/studio/library/nothing/parts")).status()).toBe(404);
  expect((await page.request.get("/studio/library/nothing")).status()).toBe(404);
  expect((await page.request.get("/studio/library/theme/nothing")).status()).toBe(404);
});

test("with two briefs in one project, each button approves the version above it", async ({
  browser,
}) => {
  const page = await signIn(browser);
  const project = await createProject(page);
  const otherTab = await page.context().newPage();
  await otherTab.goto(project);
  await submitBrief(page, "First");
  await expect(page.getByRole("button", { name: "Approve brief version 1" })).toBeVisible();
  await submitBrief(otherTab, "Second");
  await expect(otherTab.getByRole("button", { name: "Approve brief version 2" })).toBeVisible();

  // The older run now produces the newest version.
  await page.reload();
  const first = page.locator("article", { hasText: "First: A family bakery" }).locator("..");
  await first.getByLabel("What should change").fill("Again");
  await first.getByRole("button", { name: "Request a new version" }).click();
  await expect(first.getByRole("button", { name: "Approve brief version 3" })).toBeVisible();

  const second = page.locator("article", { hasText: "Second: A family bakery" }).locator("..");
  await second.getByRole("button", { name: "Approve brief version 2" }).click();
  await expect(page.getByRole("button", { name: "Approve brief version 2" })).toBeHidden();
  await expect(page.getByRole("button", { name: "Approve brief version 3" })).toBeVisible();
  // Approving the second brief moved that run on, and left the first one waiting.
  await expect(page.getByRole("button", { name: "Approve research version 1" })).toBeVisible();
});
