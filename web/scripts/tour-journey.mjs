/** Run the public guided tour, including native-dialog focus and reading-place restoration. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { join } from "node:path";
import { chromium } from "playwright";
const base = process.argv[2] || "http://127.0.0.1:8000/";
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});
const captures = process.env.READER_SCREENSHOTS;
try {
  for (const width of [1440, 390]) {
    const page = await browser.newPage({
      viewport: { width, height: width < 500 ? 844 : 920 },
      reducedMotion: width < 500 ? "reduce" : "no-preference",
    });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    const origin = new URL("#/read/sec-sum", base).href;
    await page.goto(origin);
    await page.locator('[data-document="sec-sum"]').waitFor();
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate(() => window.scrollTo(0, 230));
    // A pointer can only start the tour with its header button in view.
    if (width < 500)
      await page
        .locator('[data-tour="start"]:visible')
        .scrollIntoViewIfNeeded();
    const initial = await page.evaluate(() => ({
      y: scrollY,
      length: history.length,
    }));
    if (width < 500) await page.locator('[data-tour="start"]:visible').click();
    else await page.keyboard.press("?");
    const card = page.locator(".tour");
    async function landed(n) {
      await page
        .locator(
          '.tour[data-tour-step="' + n + '"]:not([data-waiting]) .tour__yours',
        )
        .waitFor();
      await page.waitForFunction(() => {
        const b = document.querySelector(".tour")?.getBoundingClientRect();
        return (
          b &&
          b.left >= 0 &&
          b.right <= innerWidth + 1 &&
          b.top >= 0 &&
          b.bottom <= innerHeight + 1
        );
      });
      assert.equal(
        await card.getByRole("img").getAttribute("aria-label"),
        "Step " + n + " of 6",
      );
    }
    async function shot(n) {
      if (captures) {
        await mkdir(captures, { recursive: true });
        await page.screenshot({
          path: join(captures, "tour-" + width + "-" + n + ".png"),
        });
      }
    }
    await landed(1);
    await page.waitForFunction(() => location.hash.includes("at-02-n002"));
    await shot(1);
    await card.getByRole("button", { name: "Next" }).click();
    await landed(2);
    await page.waitForFunction(
      () =>
        location.hash.includes("anchor=") &&
        !location.hash.includes("at-02-n002"),
    );
    await shot(2);
    await card.getByRole("button", { name: "Next" }).click();
    await landed(3);
    await page.waitForFunction(() =>
      [
        ...document.querySelectorAll(
          '[data-record="05-n017"] details.question',
        ),
      ].some((el) => el.open),
    );
    await shot(3);
    await card.getByRole("button", { name: "Next" }).click();
    await landed(4);
    await page.waitForFunction(() =>
      decodeURIComponent(location.hash).includes("sign-is-needed"),
    );
    await page.locator(".q-answer").waitFor();
    await shot(4);
    await card.getByRole("button", { name: "Next" }).click();
    await landed(5);
    await page.waitForFunction(() =>
      decodeURIComponent(location.hash).includes("#map/argument/lem:landau"),
    );
    await shot(5);
    await card.getByRole("button", { name: "Next" }).click();
    await landed(6);
    await page.locator("dialog.lean-view[open] .tour .tour__next").waitFor();
    await page.locator('[data-lean-note="note:rh-wrapper"]').waitFor();
    await shot(6);
    await card.getByRole("button", { name: "Done" }).click();
    await page.waitForURL(origin);
    await page.waitForFunction((y) => Math.abs(scrollY - y) < 3, initial.y);
    assert.equal(await page.evaluate(() => history.length), initial.length);
    await page.evaluate(() => scrollTo(0, 300));
    const keyboardScroll = await page.evaluate(() => scrollY);
    assert.ok(keyboardScroll > 0);
    await page.keyboard.press("?");
    await landed(1);
    await page.keyboard.press("Escape");
    await page.waitForURL(origin);
    await page.waitForFunction(() => !document.querySelector(".tour"));
    await page.waitForFunction(
      (y) => Math.abs(scrollY - y) < 3,
      keyboardScroll,
    );
    await page.keyboard.press("?");
    await landed(1);
    await card.getByRole("button", { name: "Next" }).click();
    await landed(2);
    await card.getByRole("button", { name: "Back" }).click();
    await landed(1);
    await card.getByRole("button", { name: "Skip tour" }).click();
    await page.waitForURL(origin);
    assert.deepEqual(errors, []);
    await page.close();
    console.log("Tour passed at " + width + " px.");
  }
} finally {
  await browser.close();
}
