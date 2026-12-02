/** Exercise the authored contextual guide, exact passages and pinned Lean in the built reader. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { chromium } from "playwright";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const out = process.env.READER_SCREENSHOTS;
if (out) await mkdir(out, { recursive: true });
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});
try {
  for (const [size, viewport] of Object.entries({
    desktop: { width: 1440, height: 960 },
    phone: { width: 390, height: 844 },
  })) {
    const page = await browser.newPage({ viewport });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    const open = (hash) => page.goto(new URL(hash, base).href);
    const shot = async (name) => {
      if (out)
        await page.screenshot({
          path: path.join(out, "guide-" + size + "-" + name + ".png"),
        });
    };
    await open("#/read/sec-list?anchor=at-01-t001&record=01-t001");
    await page.locator('.record[data-record="01-t001"]:visible').waitFor();
    assert.equal(await page.locator(".evidence-panel:visible .primer-context-link").count(), 0);
    await open("#/read/sec-landau?anchor=at-02-n002&record=02-n002");
    await page.locator('.record[data-record="02-n002"]:visible').waitFor();
    await page.keyboard.press("1");
    const context = page.getByRole("tabpanel", {name:"context for the passage"});
    const annotation = context.locator('[data-record="02-n002"]');
    await annotation.getByText("Sources and comparisons", { exact: true }).click();
    await annotation.locator('.primer-context-link[href*="analytic-landau"]').click();
    await page.locator(".reader-guide").getByRole("heading", {name:"How an upper bound removes zeros",exact:true}).waitFor();
    assert.match(new URL(page.url()).hash, /record=02-n002/);
    await open("#/read/sec-landau?panel=guide");
    const guide = page.locator(".reader-guide");
    await guide
      .getByRole("heading", { name: "Landau's lemma", exact: true })
      .waitFor();
    const all = guide.locator(".guide-fold");
    for (const [label, total] of [
      ["Section guides", 19],
      ["All primers", 31],
      ["Featured passages", 10],
    ]) {
      const fold = all.filter({
        has: page.locator(":scope > summary", {
          hasText: label + " (" + total + ")",
        }),
      });
      assert.equal(await fold.locator(".guide-links li").count(), total);
    }
    await shot("section");
    await guide
      .getByRole("link", {
        name: "How an upper bound removes zeros",
        exact: true,
      })
      .first()
      .click();
    const title = guide.getByRole("heading", {
      name: "How an upper bound removes zeros",
      exact: true,
    });
    await title.waitFor();
    assert(await title.evaluate((el) => document.activeElement === el));
    await guide.locator('.guide-links a[href*="label=lem%3Alandau"]').click();
    await page.waitForURL(
      (url) =>
        url.hash.includes("label=lem%3Alandau") && !url.hash.includes("panel="),
    );
    await page.goBack();
    await title.waitFor();
    await open("#/read/sec-abc?panel=guide&label=prop%3Atwoscale");
    await guide
      .locator('a[href*="primer%3Atwo-scale-residue-example"]')
      .first()
      .click();
    await guide
      .getByRole("heading", {
        name: "A four-residue model of the two cutoffs",
        exact: true,
      })
      .waitFor();
    await guide
      .locator('.guide-links a[href$="label=prop%3Atwoscale"]')
      .waitFor();
    await open("#/read/sec-sum?panel=glossary");
    await guide.getByRole("heading", { name: "All 131 terms" }).waitFor();
    await guide
      .getByRole("searchbox", { name: "Find a term" })
      .fill("Chebyshev function");
    await guide
      .getByRole("link", { name: "Chebyshev function", exact: true })
      .click();
    const term = guide.getByRole("heading", {
      name: "Chebyshev function",
      exact: true,
    });
    await term.waitFor();
    await guide
      .locator('a[href="#archive/notes/passage%3Areal-cutoff"]')
      .click();
    await page.waitForURL(
      (url) => url.hash === "#archive/notes/passage%3Areal-cutoff",
    );
    await page.goBack();
    await term.waitFor();
    await open("#/read/sec-sum?panel=glossary&term=von+Mangoldt+function");
    await guide
      .getByRole("heading", { name: "von Mangoldt function", exact: true })
      .waitFor();
    await shot("term");
    const lean = guide.locator("a[href*='lean=']").first();
    await lean.click();
    const source = page.locator("dialog.lean-view[open]");
    await source.locator("[data-lean-line]").first().waitFor();
    assert(page.url().includes("term=von+Mangoldt+function"));
    await source
      .getByRole("button", { name: "Close Annotated Lean", exact: true })
      .click();
    await guide
      .getByRole("heading", { name: "von Mangoldt function", exact: true })
      .waitFor();
    assert(!page.url().includes("lean="));
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    );
    assert.deepEqual(errors, []);
    await page.close();
  }
  console.log(
    "Reading guide passed on desktop and phone, including 19 section aids, 31 primers, 10 featured passages, 131 glossary terms, and round trips to the short edition, annotated outline and Lean.",
  );
} finally {
  await browser.close();
}
