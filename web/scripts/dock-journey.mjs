/** Check the same Landau passage in the stacked reading margin, the four panes and the phone inset. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { join } from "node:path";
import { chromium } from "playwright";
const base = process.argv[2] ?? "http://127.0.0.1:8000";
const origin = new URL(
  "#/read/sec-landau?owner=sec-landau&anchor=at-02-n002&record=02-n002",
  base,
).href;
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});
try {
  for (const [width, height] of [
    [1440, 900],
    [1366, 768],
    [1024, 768],
    [390, 844],
  ]) {
    const page = await browser.newPage({
      viewport: { width, height },
      reducedMotion: "reduce",
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.setDefaultTimeout(12000);
    await page.goto(origin, { waitUntil: "domcontentloaded" });
    const phone = width < 500;
    const selected = page
      .locator(
        (phone ? ".insert--evidence " : ".right-rail ") +
          '.passage-dock[data-record="02-n002"]:visible',
      )
      .first();
    const lead = selected.locator('[data-dock-layer="annotation"]').first();
    const source = selected.locator('[data-inline-line="160"]');
    const geometry = selected.locator(".lg__card");
    await source.waitFor();
    await geometry.nth(1).waitFor();
    await page.evaluate(() => document.fonts.ready);
    assert.match(await lead.innerText(), /boundary value/i);
    assert.match(
      await selected
        .locator("[data-inline-lean]")
        .getAttribute("data-inline-lean"),
      /exists_Ioi_subset/,
    );
    assert.equal(await source.getAttribute("data-inline-line"), "160");
    assert.ok((await geometry.count()) > 1);
    const measurements = await selected.evaluate((el) => {
      const annotation = el.querySelector('[data-dock-layer="annotation"]');
      const lean = el.querySelector('[data-dock-layer="lean"]');
      const map = el.querySelector('[data-dock-layer="map"]');
      const details = el.querySelector('[data-dock-layer="details"]');
      const follows = (a, b) =>
        !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
      const scroller = el.querySelector(".dock-reading");
      const rect = scroller.getBoundingClientRect();
      const line = el
        .querySelector("[data-inline-line]")
        .getBoundingClientRect();
      return {
        ordered:
          follows(annotation, lean) &&
          follows(lean, map) &&
          follows(map, details),
        noteTop: annotation.getBoundingClientRect().top,
        graphOnScreen: [...map.querySelectorAll(".lg__card")].filter((e) => {
          const r = e.getBoundingClientRect();
          return r.bottom > 0 && r.top < innerHeight - 6 && r.width > 0;
        }).length,
        codeVisible: line.top < rect.bottom && line.bottom > rect.top,
        visibleLines: [...el.querySelectorAll("[data-inline-line]")]
          .filter((node) => {
            const bounds = node.getBoundingClientRect();
            return bounds.top >= rect.top && bounds.bottom <= rect.bottom + 1;
          })
          .map((node) => node.dataset.inlineLine),
        canvasHeight: map.querySelector(".lg").clientHeight,
        overflow: document.documentElement.scrollWidth > innerWidth,
      };
    });
    assert.ok(measurements.ordered);
    assert.equal(measurements.overflow, false);
    if (!phone) {
      assert.ok(measurements.graphOnScreen > 1, JSON.stringify(measurements));
      assert.ok(measurements.codeVisible, JSON.stringify(measurements));
      assert.ok(
        measurements.visibleLines.length >= 3,
        "Sparse Landau graph must leave at least three complete source lines in view: " +
          JSON.stringify(measurements),
      );
      assert.ok(measurements.canvasHeight < 175, JSON.stringify(measurements));
    }
    const more = lead.getByRole("button", { name: "Show full annotation" });
    if (width === 1024) {
      assert.ok(
        measurements.visibleLines.length >= 4,
        "Narrow notebook must leave four full Lean lines beside a compact note: " +
          JSON.stringify(measurements),
      );
      await more.waitFor();
      assert.equal(
        await lead.locator(".dock-more__intro").innerText(),
        "The boundary value itself may be finite.",
      );
      const originalTop = await selected
        .locator(".dock-reading")
        .evaluate((el) => el.scrollTop);
      await more.click();
      await lead.getByRole("link", { name: "the criterion" }).waitFor();
      assert.ok(
        (await lead.locator(".dock-more__full").innerText()).includes(
          "fixes the sign of its residue",
        ),
      );
      assert.match(
        await lead
          .getByRole("link", { name: "the criterion" })
          .getAttribute("href"),
        /^#\/read\/sec-box/,
      );
      const less = lead.getByRole("button", { name: "Show less" });
      assert.equal(await less.getAttribute("aria-expanded"), "true");
      await less.focus();
      await less.press("Enter");
      await more.waitFor();
      assert.equal(await more.getAttribute("aria-expanded"), "false");
      assert.equal(
        await selected.locator(".dock-reading").evaluate((el) => el.scrollTop),
        originalTop,
      );
    } else
      assert.equal(
        await more.count(),
        0,
        "Generous and in-flow mobile views show the complete annotation.",
      );
    if (phone) await lead.scrollIntoViewIfNeeded();
    const shots = process.env.READER_SCREENSHOTS;
    if (shots) {
      await mkdir(shots, { recursive: true });
      await page.screenshot({ path: join(shots, `after-${width}.png`) });
    }
    if (!phone) {
      await page.getByRole("tab", { name: "Sources" }).click();
      const sources = page.locator(
        '.right-rail .passage-dock[data-dock-tab="sources"]',
      );
      await sources.getByRole("link", { name: "Short edition" }).waitFor();
      await page.getByRole("tab", { name: "Compare" }).click();
      await page
        .locator(".right-rail .dock-assessment")
        .getByText("Lean comparison", { exact: true })
        .waitFor();
      await page.getByRole("tab", { name: "Map", exact: true }).click();
      await page
        .locator('.right-rail .passage-dock[data-dock-tab="map"] .lg__card')
        .first()
        .waitFor();
      await page.getByRole("tab", { name: "Context", exact: true }).click();
      await lead.waitFor();
      assert.match(await lead.innerText(), /boundary value/);
    }
    if (phone) {
      await page.getByRole("tab", { name: "Map", exact: true }).click();
      const sheet = page.getByRole("dialog", { name: "Passage companion" });
      await sheet.locator(".lg__subject").waitFor();
      if (shots)
        await page.screenshot({ path: join(shots, "after-phone-map.png") });
      await sheet.getByRole("tab", { name: "Sources" }).click();
      await sheet.getByRole("link", { name: "Short edition" }).waitFor();
      await page.keyboard.press("Escape");
      await sheet.waitFor({ state: "detached" });
      await selected.locator('[data-inline-line="160"]').waitFor();
      if (shots) {
        await source.scrollIntoViewIfNeeded();
        await page.screenshot({ path: join(shots, "after-phone-source.png") });
      }
    }
    const previous = await selected.locator(".lg__subject").innerText();
    await selected.locator(".lg__card:not(.lg__subject)").first().click();
    assert.notEqual(
      await selected.locator(".lg__subject").innerText(),
      previous,
    );
    await selected.getByRole("button", { name: /Back to passage/ }).click();
    assert.match(
      await selected.locator(".lg__subject").innerText(),
      new RegExp(previous.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")),
    );
    await selected.getByRole("link", { name: "Read annotated Lean" }).click();
    await page.locator("dialog.lean-view[open]").waitFor();
    await page.keyboard.press("Escape");
    await selected.locator('[data-inline-line="160"]').waitFor();
    if (!phone) {
      const busy = new URL(
        "#/read/sec-list?owner=sec-list&anchor=at-01-t001&record=01-t001",
        base,
      ).href;
      await page.goto(busy, { waitUntil: "domcontentloaded" });
      const dense = page.locator(
        '.right-rail .passage-dock[data-record="01-t001"]',
      );
      await dense.locator(".lg__card").nth(4).waitFor();
      await dense.locator("[data-inline-line]").first().waitFor();
      const stats = await dense.evaluate((el) => {
        const bounds = el
          .querySelector(".dock-reading")
          .getBoundingClientRect();
        const code = [...el.querySelectorAll("[data-inline-line]")].filter(
          (line) => {
            const b = line.getBoundingClientRect();
            return b.top >= bounds.top && b.bottom <= bounds.bottom + 1;
          },
        );
        const seen = [...el.querySelectorAll(".lg__card")].filter((card) => {
          const b = card.getBoundingClientRect();
          return b.bottom > 0 && b.top < innerHeight;
        });
        return {
          lines: code.length,
          cards: seen.length,
          canvas: el.querySelector(".lg").clientHeight,
        };
      });
      assert.ok(
        stats.lines > 0 && stats.cards >= 3,
        "Busy proof neighbourhood must share the screen with its code: " +
          JSON.stringify(stats),
      );
      assert.ok(
        stats.canvas > measurements.canvasHeight,
        "Graph height must respond to its own content",
      );
      if (shots)
        await page.screenshot({ path: join(shots, `after-busy-${width}.png`) });
      console.log(
        `${width}×${height}: ${measurements.visibleLines.length} complete Landau lines, ${measurements.canvasHeight}px canvas. The busier example shows ${stats.lines} complete lines and ${stats.cards} cards.`,
      );
    }
    if (width === 1024) {
      const short = new URL(
        "#/read/sec-landau?owner=sec-landau&anchor=at-l021&record=l028",
        base,
      ).href;
      await page.goto(short, { waitUntil: "domcontentloaded" });
      const compact = page
        .locator(
          '.right-rail .passage-dock[data-record="l028"] [data-dock-layer="annotation"]',
        )
        .first();
      await compact.waitFor();
      assert.match(await compact.innerText(), /Tonelli justification/);
      assert.equal(
        await compact
          .getByRole("button", { name: "Show full annotation" })
          .count(),
        0,
        "Short note stays in full",
      );
    }
    assert.deepEqual(errors, []);
    console.log(
      `${width}×${height}: authored note, pinned source, clickable local graph, return to exact passage.`,
    );
    await page.close();
  }
} finally {
  await browser.close();
}
