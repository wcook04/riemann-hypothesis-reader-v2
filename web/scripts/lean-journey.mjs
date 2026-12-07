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
    page.setDefaultTimeout(20000);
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
    await page.goto(new URL("#/read/sec-list?record=01-t003", base).href);
    const dock = page.locator(".inline-lean").filter({ visible: true }).first();
    await dock.locator('[data-lean-note="note:rh-wrapper"]').waitFor();
    const inlineLine = dock.locator('[data-inline-line="5"]');
    const explanation = page.locator('.passage-dock[data-record="01-t003"] [data-dock-layer="annotation"]')
      .filter({ visible: true }).first();
    await explanation.waitFor();
    assert.match(await explanation.innerText(), /uses the library’s formulation/);
    assert.ok(await explanation.evaluate((el) =>
      el.getBoundingClientRect().bottom <=
        el.closest(".dock-reading").querySelector(".inline-lean__source").getBoundingClientRect().top,
    ), "The declaration annotation sits above the Lean excerpt");
    assert.equal(await dock.getByText("About this declaration").count(), 0);
    assert.equal(
      await inlineLine.locator("code").textContent(),
      "theorem riemannHypothesis : RiemannHypothesis := New.zeta_zeros_on_line New.grh",
    );
    assert.ok(
      await inlineLine.evaluate((el) =>
        Boolean(
          el.parentElement
            .querySelector("[data-lean-note]")
            .compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING,
        ),
      ),
    );
    await inlineLine
      .getByRole("link", { name: "New.grh", exact: true })
      .click();
    await page
      .locator('.inline-lean[data-inline-lean="New.grh"]')
      .filter({ visible: true })
      .waitFor();
    const library = await page.request
      .get(new URL("data/lean/index.json", base).href)
      .then((r) => r.json());
    const source = await page.request
      .get(
        new URL(
          "data/lean/modules/" + library.declarations["New.grh"] + ".json",
          base,
        ).href,
      )
      .then((r) => r.json());
    const [first, last] = source.declarations["New.grh"].declarationLines;
    await dock
      .locator('[data-inline-line="' + last + '"]')
      .waitFor({ state: "attached" });
    const continuous = await dock
      .locator("[data-inline-line]")
      .evaluateAll((lines) =>
        lines.map((line) => Number(line.dataset.inlineLine)),
      );
    assert.deepEqual(
      continuous,
      Array.from({ length: last - first + 1 }, (_, i) => first + i),
    );
    assert.equal(
      await dock
        .getByRole("button", { name: /Earlier lines|More lines/ })
        .count(),
      0,
    );
    assert.equal(await page.locator("dialog.lean-view[open]").count(), 0);
    await page.goBack();
    await dock.locator('[data-inline-line="5"]').waitFor();
    await page.goForward();
    await dock
      .locator('[data-inline-line="' + last + '"]')
      .waitFor({ state: "attached" });
    await dock
      .getByRole("button", { name: /Back to riemannHypothesis/ })
      .click();
    await dock.locator('[data-inline-line="5"]').waitFor();
    if (screenshots)
      await dock.screenshot({
        path: path.join(screenshots, `inline-lean-${size}.png`),
      });
    await dock.getByRole("link", { name: "Open Lean source" }).click();
    await dialog.locator('[data-lean-note="note:rh-wrapper"]').waitFor();
    await page.keyboard.press("Escape");
    await dialog.waitFor({ state: "detached" });
    assert.match(new URL(page.url()).hash, /record=01-t003/);
    await page.goto(new URL("#/read/sec-list?record=01-t010", base).href);
    await dock.locator('[data-inline-line="317"].is-active').waitFor();
    const cited = await dock
      .locator(".is-cited")
      .evaluateAll((lines) =>
        lines.map((line) => Number(line.dataset.inlineLine)),
      );
    assert.deepEqual(cited, [317, 318, 319, 320]);
    const passage = page.locator(".passage-dock:visible").first();
    const pinned = passage.getByRole("link", { name: /^Pinned file/ });
    assert.equal(await pinned.count(), 0);
    await passage.getByText("Extra details", { exact: true }).click();
    await pinned.waitFor();
    assert.match(
      await pinned.getAttribute("href"),
      /TwistedLattice\.lean#L317-L320$/,
    );
    await dock.getByRole("button", { name: "Select source line 319" }).click();
    assert.match(
      await pinned.getAttribute("href"),
      /TwistedLattice\.lean#L319$/,
    );
    await page.goto(
      new URL("#/read/sec-list?lean=New.gaussianMellin_eq&leanLine=186", base)
        .href,
    );
    await dialog.locator('[data-lean-line="186"].is-active').waitFor();
    await dialog.locator('[data-lean-line="193"]').waitFor();
    assert.equal(
      await dialog
        .getByRole("button", {
          name: /Show full declaration|Show cited excerpt/,
        })
        .count(),
      0,
    );
    assert.deepEqual(errors, []);
    await page.close();
    console.log("Passed annotated Lean journey at " + size + " size");
  }
} finally {
  await browser.close();
}
