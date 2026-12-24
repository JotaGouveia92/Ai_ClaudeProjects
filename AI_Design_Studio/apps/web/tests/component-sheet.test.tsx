import { Button } from "@studio/design-system/components/button";
import { Segmented } from "@studio/design-system/components/choice";
import { Accordion } from "@studio/design-system/components/accordion";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import { ComponentSheet } from "@/components/component-sheet";

describe("the components", () => {
  it.each(["en", "pt"] as const)("gives every control a name, in %s", (language) => {
    const html = renderToStaticMarkup(<ComponentSheet language={language} />);
    const controls = [...html.matchAll(/<(?:input|select|textarea)[^>]*>/g)];
    expect(controls.length).toBeGreaterThan(10);
    for (const { 0: control, index } of controls) {
      const id = /id="([^"]+)"/.exec(control)?.[1];
      const before = html.slice(0, index);
      const named =
        control.includes("aria-label=") ||
        (id !== undefined && html.includes(`for="${id}"`)) ||
        before.lastIndexOf("<label") > before.lastIndexOf("</label>");
      expect(named, control).toBe(true);
    }
    for (const [button, words] of html.matchAll(/<button[^>]*>(.*?)<\/button>/g)) {
      expect(button.includes("aria-label=") || words!.replace(/<[^>]*>/g, "")).toBeTruthy();
    }
    const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(([, id]) => id);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it("keeps every answer in the page while its row is closed", () => {
    const html = renderToStaticMarkup(<Accordion items={[{ title: "Q", text: "<b>A</b>" }]} />);
    expect(html).toContain("&lt;b&gt;A");
    expect(html).not.toContain("<details open");
  });

  it("starts with the chosen option and no other", () => {
    const options = ["a", "b"].map((value) => ({ value, label: value }));
    const html = renderToStaticMarkup(
      <Segmented legend="Pick" name="pick" defaultValue="b" options={options} />,
    );
    expect(html.match(/checked=""/g)).toHaveLength(1);
    expect(html).toMatch(/checked=""[^>]*value="b"|value="b"[^>]*checked=""/);
  });

  it("lets a link look like a button and stay a link", () => {
    const html = renderToStaticMarkup(
      <Button asChild size="large">
        <a href="#x">Go</a>
      </Button>,
    );
    expect(html).toMatch(/^<a [^>]*href="#x"/);
  });
});
