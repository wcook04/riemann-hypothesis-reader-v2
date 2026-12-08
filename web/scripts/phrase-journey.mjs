/** Inspect manuscript marking, keyboard/touch, line reflow and the 21-section cost. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { join } from "node:path";
import { chromium } from "playwright";

const url = process.argv[2] || "http://127.0.0.1:8000/";
const dir = process.env.READER_SCREENSHOTS;
const baseline = process.argv[3] === "--baseline";
const label = baseline ? "before" : "after";
if (dir) await mkdir(dir, { recursive: true });
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});
try {
  for (const width of [1440, 390]) {
    const p = await browser.newPage({
      viewport: { width, height: width === 390 ? 844 : 920 },
      hasTouch: width === 390,
      reducedMotion: "reduce",
    });
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    await p.addInitScript(() => {
      window.laidOut = new Set();
      const boxes = Element.prototype.getClientRects;
      Element.prototype.getClientRects = function () {
        if (this.matches(".topic-phrase,.topic-formula"))
          window.laidOut.add(
            this.closest("[data-document]")?.getAttribute("data-document"),
          );
        return boxes.call(this);
      };
    });
    await p.goto(url);
    await p.waitForFunction(
      () =>
        document.querySelectorAll("#paper .prose[data-document]").length >= 21,
    );
    await p.evaluate(() => document.fonts.ready);
    const openTiming = await p.evaluate(() => Math.round(performance.now()));
    const scope = p.locator('[data-document="sec-list"]');
    const key = "at-01-t001";
    const mark = scope.locator('button[data-anchor="' + key + '"]');
    await mark.scrollIntoViewIfNeeded();
    const phrase = scope
      .locator('.rh-math[data-topic-anchor="' + key + '"]')
      .first();
    await phrase.waitFor();
    if (!baseline) await scope.locator(".part__ticks .tick").first().waitFor();
    // Frame the identical printed statement after the initial section restoration.
    await phrase.evaluate(async (el) => {
      const paper = el.closest("#paper");
      for (let i = 0; i < 12; i++) {
        await new Promise(requestAnimationFrame);
        paper.scrollBy({
          top: el.getBoundingClientRect().top - innerHeight * 0.55,
          behavior: "instant",
        });
      }
    });
    const shown = await phrase.boundingBox();
    assert(Math.abs(shown.y - (width === 390 ? 844 : 920) * 0.55) < 8);
    await p.mouse.move(0, 0);
    if (dir)
      await p.screenshot({ path: join(dir, label + "-" + width + ".png") });
    const initial = await p.evaluate(() => ({
      sections: document.querySelectorAll("#paper [data-manuscript-part]")
        .length,
      marked: document.querySelectorAll("#paper .reader-anchor").length,
      quietEndpoints: document.querySelectorAll("#paper [data-phrase-mark]")
        .length,
      measured: [...window.laidOut].length,
      layers: document.querySelectorAll("#paper .part__ticks").length,
      ticks: document.querySelectorAll("#paper .part__ticks .tick").length,
    }));
    if (!baseline) {
      assert(
        initial.quietEndpoints > 100 && initial.measured < initial.sections,
      );
      assert(initial.layers > 0 && initial.layers < initial.sections);
      assert.equal(
        await mark.evaluate((el) => getComputedStyle(el).fontSize),
        "0px",
      );
      assert.equal(
        await scope
          .locator(".reader-anchor.has-expansion[data-phrase-mark]")
          .count(),
        0,
      );
      assert.equal(
        await p
          .locator("#paper .reader-anchor[data-phrase-mark]:not([aria-label])")
          .count(),
        0,
      );
      const unpainted = await p
        .locator(
          "#paper button.reader-anchor:not([data-phrase-mark]):not(.has-expansion)",
        )
        .first()
        .evaluate((el) => ({
          label: el.textContent,
          size: parseFloat(getComputedStyle(el).fontSize),
        }));
      assert(unpainted.size > 0 && unpainted.label);

      const line = scope
        .locator('.part__ticks [data-topic-anchor="' + key + '"]')
        .first();
      const geometry = () =>
        line.evaluate((el) => {
          const phrase = el
            .closest("[data-document]")
            .querySelector(
              '.rh-math[data-topic-anchor="' + el.dataset.topicAnchor + '"]',
            );
          const a = el.getBoundingClientRect(),
            b = phrase.getBoundingClientRect();
          return {
            left: a.left,
            length: a.width,
            top: a.top,
            bottom: a.bottom,
            delta: Math.abs(a.top - b.top),
            source: b.top,
          };
        });
      let rect = await geometry();
      assert(rect.length > 0 && rect.delta < 6, JSON.stringify(rect));
      // Resizing the actual viewport must move the strip with its words.
      await p.setViewportSize({
        width: width - 28,
        height: width === 390 ? 820 : 920,
      });
      await p.waitForFunction((key) => {
        const root = document.querySelector('[data-document="sec-list"]');
        const a = root
          .querySelector('.part__ticks [data-topic-anchor="' + key + '"]')
          .getBoundingClientRect();
        const b = root
          .querySelector('.rh-math[data-topic-anchor="' + key + '"]')
          .getBoundingClientRect();
        return Math.abs(a.top - b.top) < 6;
      }, key);
      async function closeRecord() {
        // A URL is updated before React installs the new record's key handler.
        // Operate its actual visible close control once the record has mounted.
        await p.locator('[data-record="01-t001"]:visible').first().waitFor();
        await p
          .getByRole("button", { name: "Close evidence", exact: true })
          .first()
          .click();
        await p.waitForFunction(() => !location.hash.includes("record="));
      }
      if (width === 390) await line.tap();
      else await line.click();
      await p.waitForFunction(() => location.hash.includes("record=01-t001"));
      assert(await mark.getAttribute("aria-label"));
      await closeRecord();
      await mark.focus();
      await p.keyboard.press("Enter");
      await p.waitForFunction(() => location.hash.includes("record=01-t001"));
      await closeRecord();
      if (width === 390) await phrase.tap();
      else await phrase.click();
      await p.waitForFunction(() => location.hash.includes("record=01-t001"));
      await closeRecord();
      await p.setViewportSize({ width, height: width === 390 ? 844 : 920 });
    }
    const frames = await p.evaluate(async () => {
      const paper = document.querySelector("#paper");
      paper.scrollTo({ top: 0, behavior: "instant" });
      const times = [];
      let then = performance.now();
      for (let i = 0; i < 36; i++) {
        paper.scrollBy({ top: paper.clientHeight * 0.25, behavior: "instant" });
        await new Promise(requestAnimationFrame);
        const now = performance.now();
        times.push(now - then);
        then = now;
      }
      times.sort((a, b) => a - b);
      return {
        medianMs: Math.round(times[18]),
        p95Ms: Math.round(times[34]),
        sectionsMeasured: [...window.laidOut].length,
      };
    });
    console.log(JSON.stringify({ label, width, openTiming, initial, frames }));
    assert.deepEqual(errors, []);
    await p.close();
  }
} finally {
  await browser.close();
}
