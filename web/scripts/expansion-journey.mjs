/** The automatic margin preview and the explicitly opened expansion are separate reading surfaces. */
import assert from "node:assert/strict";
import { chromium } from "playwright";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || undefined });
const exact = (page, anchor, owner = "#paper") =>
  page.locator(owner + ' button[data-anchor="' + anchor + '"]');
const preview = (page) => page.locator(".margin-detail:visible");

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

async function trace(page, moves) {
  return page.evaluate(async (moves) => {
    const paper = document.getElementById("paper");
    const start = paper.scrollTop;
    const result = [];
    for (const offset of moves) {
      paper.scrollTop = start + offset;
      await new Promise(requestAnimationFrame);
      await new Promise(requestAnimationFrame);
      const card = document.querySelector(".margin-detail:not([hidden])");
      const button = card?.querySelector(".margin-detail__open");
      if (card && button) {
        result.push({
          title: card.querySelector(".margin-detail__title")?.textContent,
          top: card.getBoundingClientRect().top,
          action: button.getBoundingClientRect().top,
        });
      }
    }
    return result;
  }, moves);
}

function metrics(frames) {
  const span = (key) =>
    Math.max(...frames.map((frame) => frame[key])) -
    Math.min(...frames.map((frame) => frame[key]));
  return {
    frames: frames.length,
    titles: new Set(frames.map((frame) => frame.title)).size,
    cardTravel: Math.round(span("top")),
    actionTravel: Math.round(span("action")),
  };
}

async function motion() {
  const { page, errors } = await widePage();
  try {
    const card = preview(page);
    await land(page, "at-intro-analytic");
    await card.getByText("How the tail deficit excludes a candidate zero", { exact: true }).waitFor();
    await card.locator(".margin-detail__lead").waitFor();
    const slow = metrics(await trace(page, Array.from({ length: 80 }, (_, i) => i * 6)));
    assert.ok(slow.titles >= 2, JSON.stringify(slow));
    assert.ok(slow.frames >= 72 && slow.cardTravel <= 12 && slow.actionTravel <= 12, JSON.stringify(slow));

    await land(page, "at-cm-formal-group");
    await card.getByText("Height two and the elliptic factorial divisibility rate", { exact: true }).waitFor();
    const fast = metrics(await trace(page, [20, 365, 54, -216, 359, -151, 372, 53, -189, 432, 0]));
    assert.ok(fast.frames >= 8 && fast.titles <= 2 && fast.cardTravel <= 12 && fast.actionTravel <= 12, JSON.stringify(fast));
    await card.getByText("Height two and the elliptic factorial divisibility rate", { exact: true }).waitFor();

    await page.emulateMedia({ reducedMotion: "reduce" });
    await land(page, "at-intro-gram");
    await exact(page, "at-intro-gram").hover();
    await card.getByText("Positive Gram determinants for independent families", { exact: true }).waitFor();
    await card.getByRole("button", { name: "Open expansion" }).focus();
    const focus = await page.evaluate(() => document.activeElement?.className);
    assert.equal(focus, "margin-detail__open");
    await page.keyboard.press("Enter");
    await page.locator('[data-expansion="intro-gram"] [data-document="intro-gram"]').waitFor();
    assert.deepEqual(errors, []);
    console.log("Margin preview", JSON.stringify({ slow, fast }));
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
    await page.locator(".read.reader[data-columns]").waitFor();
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
    await page.getByRole("tab", { name: "Sources" }).click();
    await page.getByRole("tab", { name: "Sources", selected: true }).waitFor();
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
    await page.getByRole("tab", { name: "Context" }).click();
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
    await page.setViewportSize({ width: 1100, height: 900 });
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
  if (process.argv[3] !== "held") await motion();
  if (process.argv[3] !== "motion") {
    await independent();
    await changeLayout();
  }
} finally {
  await browser.close();
}
