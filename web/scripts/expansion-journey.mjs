/** Exercise a full expansion without changing the paper measure. */
import assert from "node:assert/strict";
import { chromium } from "playwright";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || undefined });
const exact = (page, anchor, owner = "#paper") =>
  page.locator(owner + ' button[data-anchor="' + anchor + '"]');

async function widePage() {
  const page = await browser.newPage({
    viewport: { width: 2560, height: 1236 },
    colorScheme: "dark",
  });
  const errors = [];
  page.setDefaultTimeout(12000);
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(new URL("#/read/sec-list", base).href);
  await page.waitForFunction(() => document.querySelectorAll("#paper [data-document]").length >= 21);
  await page.evaluate(() => document.fonts.ready);
  return { page, errors };
}

async function land(page, anchor, offset = 14) {
  const mark = exact(page, anchor);
  await mark.waitFor({ state: "attached" });
  // Release the one-time source positioning as keyboard reading would.
  await page.locator("#paper").evaluate((el) => el.focus({ preventScroll: true }));
  await page.keyboard.press("Shift");
  await mark.evaluate(async (el, offset) => {
    const paper = el.closest("#paper");
    const bounds = paper.getBoundingClientRect();
    const tools = paper.querySelector(".paper-tools").getBoundingClientRect();
    const line = tools.bottom + (bounds.bottom - tools.bottom) * 0.3;
    for (let n = 0; n < 3; n++) {
      paper.scrollTop += el.getBoundingClientRect().top - line + offset;
      await new Promise(requestAnimationFrame);
    }
  }, offset);
}

async function stableMeasure(width, savedSplit) {
  const page = await browser.newPage({
    viewport: { width, height: width === 2560 ? 1313 : 790 },
    reducedMotion: savedSplit ? "reduce" : "no-preference",
  });
  try {
    if (savedSplit) {
      await page.addInitScript(() => {
        localStorage.setItem("rhv2-reader-paper-share:./", "0.42");
      });
    }
    const hash = "#/read/sec-cm";
    await page.goto(new URL(hash + "?pane=sources", base).href);
    await page.waitForFunction(() => document.querySelectorAll("#paper [data-document]").length >= 21);
    await page.evaluate(() => document.fonts.ready);
    const anchor = "at-cm-elliptic-census";
    const mark = exact(page, anchor);
    const prose = page.locator('#paper .prose[data-document="sec-cm"]');
    const paper = page.locator("#paper");
    const expansion = page.locator('[data-expansion="cm-elliptic-census"]');
    await land(page, anchor);
    const measure = () => prose.evaluate((el) => {
      const box = el.getBoundingClientRect();
      return { x: box.x, width: box.width };
    });
    const matches = (actual, expected) => {
      assert.ok(Math.abs(actual.x - expected.x) <= 1, JSON.stringify({ actual, expected }));
      assert.ok(Math.abs(actual.width - expected.width) <= 1, JSON.stringify({ actual, expected }));
    };
    assert.equal(await page.locator(".reader").getAttribute("data-paper-split") !== null, savedSplit);
    const before = await measure();
    assert.ok(before.width >= (savedSplit ? 620 : 635) && before.width <= 745, JSON.stringify(before));
    assert.equal(await page.getByRole("tablist", { name: "Passage views" }).count(), 0);
    await mark.hover();
    await page.locator("#desktop-companion .exp-link").filter({ hasText: "The elliptic census" }).waitFor();
    matches(await measure(), before);
    const y = (await mark.boundingBox()).y;
    const frames = page.evaluate(async () => {
      const el = document.querySelector('#paper .prose[data-document="sec-cm"]');
      const positions = [];
      for (let frame = 0; frame < 25; frame++) {
        await new Promise(requestAnimationFrame);
        const { x, width } = el.getBoundingClientRect();
        positions.push({ x, width });
      }
      return positions;
    });
    await mark.click();
    await expansion.locator('[data-document="cm-elliptic-census"]').waitFor();
    for (const position of await frames) matches(position, before);
    matches(await measure(), before);
    assert.ok(Math.abs((await mark.boundingBox()).y - y) <= 2, "Opening keeps the visible source in place");
    assert.ok(await paper.evaluate((el) => el.scrollWidth <= el.clientWidth + 1));
    assert.ok(await expansion.evaluate((el) => el.scrollWidth <= el.clientWidth + 1));
    assert.ok(!(new URL(page.url()).hash.includes("pane=")));
    await expansion.getByRole("button", { name: "Close expansion" }).click();
    await expansion.waitFor({ state: "detached" });
    matches(await measure(), before);
    await page.goBack();
    await expansion.locator("table").first().waitFor({ state: "attached" });
    matches(await measure(), before);
    console.log(width + "px: paper text holds " + Math.round(before.width) + "px through the CM computation" +
      (savedSplit ? " with a saved split." : " with the default split."));
  } finally {
    await page.close();
  }
}

async function wideContext() {
  const page = await browser.newPage({ viewport: { width: 2560, height: 1313 } });
  try {
    await page.goto(new URL("#/read/sec-cm?anchor=at-03-n011&record=03-n011", base).href);
    const dock = page.locator("#desktop-companion");
    await dock.locator(".dock-connections .lg").waitFor();
    await page.evaluate(() => document.fonts.ready);
    const layout = () => dock.evaluate((el) => {
      const box = (selector) => el.querySelector(selector).getBoundingClientRect().toJSON();
      return {
        rail: el.getBoundingClientRect().toJSON(),
        reading: box(".dock-reading"),
        connections: box(".dock-connections"),
        graph: box(".dock-graph"),
        scrollWidth: el.scrollWidth,
        clientWidth: el.clientWidth,
      };
    });
    const wide = await layout();
    assert.ok(Math.abs(wide.reading.left - wide.rail.left) <= 1);
    assert.ok(Math.abs(wide.reading.right - wide.connections.left) <= 1);
    assert.ok(wide.rail.right - wide.connections.right <= 12);
    assert.ok(Math.abs(wide.reading.top - wide.graph.top) <= 1);
    assert.ok(wide.reading.width >= 600 && wide.graph.width >= 750);
    assert.ok(wide.scrollWidth <= wide.clientWidth + 1);
    await page.setViewportSize({ width: 1440, height: 790 });
    await page.waitForFunction(() => getComputedStyle(document.querySelector(".passage-dock")).display !== "grid");
    const stacked = await layout();
    assert.ok(Math.abs(stacked.reading.left - stacked.connections.left) <= 1);
    assert.ok(stacked.graph.top >= stacked.reading.bottom - 1);
    console.log("Wide Context lays out the annotation and graph across the whole pane, then stacks them at laptop width.");
  } finally {
    await page.close();
  }
}

async function independent() {
  const { page, errors } = await widePage();
  try {
    const expansion = page.locator('[data-reader-scroll="expansion"]');
    const evidence = page.locator("#desktop-companion");
    await exact(page, "at-intro-analytic").click();
    await expansion.locator('[data-document="intro-analytic"]').waitFor();
    await page.locator(".right-rail[data-columns]").waitFor();
    const expandedOffset = await expansion.evaluate((el) => {
      el.scrollTop = 175;
      return el.scrollTop;
    });
    assert.ok(expandedOffset > 50);
    await land(page, "at-02-n002");
    await page.waitForURL((u) => u.hash.startsWith("#/read/sec-landau") && u.hash.includes("expansion=intro-analytic"));
    await evidence.locator('[data-record="02-n002"]').waitFor();
    assert.equal(await expansion.evaluate((el) => el.scrollTop), expandedOffset);
    await page.locator('#paper .topic-phrase[data-topic-anchor="at-02-n002"]').first().click();
    await page.waitForURL((u) => u.hash.includes("anchor=at-02-n002") && u.hash.includes("expansion=intro-analytic"));
    await expansion.locator('[data-document="intro-analytic"]').waitFor();
    assert.equal(await expansion.evaluate((el) => el.scrollTop), expandedOffset);
    await expansion.getByRole("button", { name: "Source in paper" }).click();
    await page.waitForFunction(() => {
      const marker = document.querySelector('#paper button[data-anchor="at-intro-analytic"]');
      const paper = document.getElementById("paper");
      const box = marker?.getBoundingClientRect();
      return box && box.top >= paper.querySelector(".paper-tools").getBoundingClientRect().bottom &&
        box.bottom <= paper.getBoundingClientRect().bottom;
    });

    await page.locator("#contents-rail").getByRole("link", { name: /The smoothed prime-power sum/i }).click();
    await page.waitForURL((u) => u.hash.startsWith("#/read/sec-sum") && u.hash.includes("expansion=intro-analytic"));
    await expansion.locator('[data-document="intro-analytic"]').waitFor();
    assert.equal(await expansion.evaluate((el) => el.scrollTop), expandedOffset);

    await exact(page, "at-landau-measurable-proof").click();
    await expansion.locator('[data-document="landau-measurable-proof"]').waitFor();
    assert.equal(await page.locator("[data-expansion]").count(), 1);
    await expansion.locator('.topic-phrase[data-topic-anchor="at-02-n003"]').first().click();
    await page.waitForURL((u) => u.hash.includes("anchor=at-02-n003") && u.hash.includes("expansion=landau-measurable-proof"));
    await evidence.locator('[data-inline-line]').first().waitFor();
    const nestedAddress = page.url();
    await page.getByRole("link", { name: "Proof maps", exact: true }).click();
    await page.getByRole("button", { name: /Back to paper/ }).click();
    await page.waitForURL(nestedAddress);
    await expansion.locator('[data-document="landau-measurable-proof"]').waitFor();
    await evidence.locator('[data-inline-line]').first().waitFor();
    await expansion.getByRole("button", { name: "Close expansion" }).click();
    await expansion.waitFor({ state: "detached" });
    await page.goBack();
    await expansion.locator('[data-document="landau-measurable-proof"]').waitFor();
    await page.goForward();
    await expansion.waitFor({ state: "detached" });
    assert.deepEqual(errors, []);
    console.log("The expansion and the companion read, scroll and navigate independently.");
  } finally {
    await page.close();
  }
}

async function changeLayout() {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const label = "loc-eq:fourth-power-midpoint";
  const expansion = "box-fourth-power-average";
  const hash = "#/read/sec-box?" + new URLSearchParams({
    expansion,
    owner: expansion,
    label: "eq:fourth-power-midpoint",
  });
  const reached = (host) => page.waitForFunction(({ host, label }) => {
    const target = document.getElementById(label);
    const area = target?.closest("[data-reader-scroll]");
    const top = target?.getBoundingClientRect().top;
    return area?.getAttribute("data-reader-scroll") === host &&
      top > 150 && top < innerHeight - 50 && document.activeElement === target;
  }, { host, label });
  try {
    await page.goto(new URL(hash, base).href);
    await reached("expansion");
    await page.setViewportSize({ width: 1000, height: 900 });
    await reached("paper");
    await page.setViewportSize({ width: 1920, height: 1080 });
    await reached("expansion");
    assert.equal(new URL(page.url()).hash, hash);
    console.log("The addressed equation keeps its place and focus as the expansion changes columns.");
  } finally {
    await page.close();
  }
}

try {
  if (process.argv[3] !== "held") {
    await wideContext();
    for (const width of [1440, 2560]) {
      await stableMeasure(width, false);
      await stableMeasure(width, true);
    }
  }
  if (process.argv[3] !== "motion") {
    await independent();
    await changeLayout();
  }
} finally {
  await browser.close();
}
