/** Follow exact source lines, authored notes, dependencies and paper backlinks at both reading sizes. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { chromium } from "playwright";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const screenshots = process.env.READER_SCREENSHOTS;
if (screenshots) await mkdir(screenshots, { recursive: true });
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});
try {
  for (const [size, viewport] of Object.entries({
    desktop: { width: 1440, height: 960 },
    phone: { width: 390, height: 844 },
  })) {
    const page = await browser.newPage({ viewport, colorScheme: "light" });
    const errors = [];
    page.on("pageerror", (err) => errors.push(err.message));
    await page.goto(
      new URL("#/read/sec-list?lean=riemannHypothesis&leanLine=5", base).href,
    );
    const dialog = page.locator("dialog.lean-view[open]");
    await dialog.locator('[data-lean-note="note:rh-wrapper"]').waitFor();
    assert.match(
      await dialog.locator(".lean-view__declaration").innerText(),
      /The Riemann hypothesis/,
    );
    const line = dialog.locator('[data-lean-line="5"]');
    assert.equal(
      await line.locator("code").textContent(),
      "theorem riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line New.grh",
    );
    assert.equal(await line.locator('a[title="Open New.grh"]').count(), 1);
    assert.ok(
      await line.evaluate((el) =>
        Boolean(
          el.parentElement
            .querySelector('[data-lean-note="note:rh-wrapper"]')
            .compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING,
        ),
      ),
    );
    if (screenshots)
      await page.screenshot({
        path: path.join(screenshots, `lean-source-${size}.png`),
      });
    assert.ok(await dialog.evaluate((d) => d.scrollWidth <= d.clientWidth + 1));
    await dialog.locator("summary").filter({ hasText: "Proof trails" }).click();
    const trail = dialog.locator('[data-lean-trail="rh-to-main"]');
    assert.match(await trail.innerText(), /From RH to the main inequality/);
    await trail.getByRole("link", { name: "Next step" }).click();
    await dialog
      .locator(".lean-view__declaration code")
      .filter({ hasText: "New.grh" })
      .waitFor();
    assert.match(await trail.innerText(), /Step 2 of 6/);
    assert.match(
      await trail.getByRole("link", { name: "line 262" }).getAttribute("href"),
      /leanLine=262/,
    );
    await trail.getByRole("link", { name: "Previous step" }).click();
    await dialog.locator('[data-lean-note="note:rh-wrapper"]').waitFor();
    await line.locator('a[title="Open New.grh"]').click();
    await dialog
      .locator(".lean-view__declaration code")
      .filter({ hasText: "New.grh" })
      .waitFor();
    await page.goBack();
    await dialog.locator('[data-lean-note="note:rh-wrapper"]').waitFor();
    await dialog.getByRole("button", { name: "Show whole file" }).click();
    await dialog.locator('[data-lean-line="1"]').waitFor();
    await dialog.getByLabel("Go to line").fill("13");
    await dialog.getByRole("button", { name: "Go", exact: true }).click();
    await dialog.locator('[data-lean-line="13"].is-active').waitFor();
    await dialog.getByLabel("Go to line").fill("100000");
    await dialog.getByRole("button", { name: "Go", exact: true }).click();
    assert.equal(
      await dialog.getByLabel("Go to line").getAttribute("aria-invalid"),
      "true",
    );
    await page.keyboard.press("Escape");
    await dialog.waitFor({ state: "detached" });
    assert.equal(new URL(page.url()).hash, "#/read/sec-list");
    await page.goto(new URL("#/read/sec-list?record=01-t001", base).href);
    await page
      .locator("[data-open-lean]")
      .filter({ visible: true })
      .first()
      .click();
    await dialog
      .locator(".lean-view__declaration code")
      .filter({ hasText: "LFunction_ne_zero_of_half_lt_re" })
      .waitFor();
    await dialog.getByRole("button", { name: "Close Annotated Lean" }).click();
    assert.match(new URL(page.url()).hash, /record=01-t001/);
    assert.deepEqual(errors, []);
    await page.close();
    console.log("Passed annotated Lean journey at " + size + " size");
  }
} finally {
  await browser.close();
}
