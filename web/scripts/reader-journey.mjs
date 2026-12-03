/** Exercise the public reading path against an already served static build. */
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { mkdir } from "node:fs/promises";
import path from "node:path";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const captures = process.env.READER_SCREENSHOTS;
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});
const page = await browser.newPage({
  viewport: { width: 1440, height: 900 },
  colorScheme: "light",
  reducedMotion: "reduce",
});
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
async function snapshot(name) {
  if (!captures) return;
  await page.evaluate(async () => {
    await document.fonts.ready;
    await new Promise((resolve) =>
      requestAnimationFrame(() => requestAnimationFrame(resolve)),
    );
  });
  await mkdir(captures, { recursive: true });
  await page.screenshot({
    path: path.join(captures, name + ".png"),
    animations: "disabled",
  });
}
async function contrast() {
  const ratios = await page
    .locator(".read-nav,.topbar__view[href='#map'],.mode-switch__side")
    .evaluateAll((els) => {
      function luminance(rgb) {
        return rgb
          .match(/\d+(?:\.\d+)?/g)
          .slice(0, 3)
          .map(Number)
          .map((v) => {
            const s = v / 255;
            return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
          })
          .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
      }
      return els.map((el) => {
        let bg = "",
          node = el;
        while (node) {
          bg = getComputedStyle(node).backgroundColor;
          if (!["transparent", "rgba(0, 0, 0, 0)"].includes(bg)) break;
          node = node.parentElement;
        }
        const l1 = luminance(getComputedStyle(el).color),
          l2 = luminance(bg);
        return {
          label: el.textContent,
          ratio: (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05),
        };
      });
    });
  for (const { label, ratio } of ratios)
    assert.ok(ratio >= 4.5, label + " has text contrast " + ratio.toFixed(2));
}
async function readFile(file) {
  const response = await page.request.get(new URL(file, base).href);
  assert.ok(response.ok(), file + " returned " + response.status());
  return response.json();
}
try {
  const index = await readFile("data/reader.json");
  await page.goto(base.href);
  await page.locator('.title-page [data-document="front"]').waitFor();
  await page.evaluate(() => document.fonts.ready);
  await page
    .getByRole("region", { name: "Proof overview" })
    .getByRole("link", { name: /Whole map|Explore the argument map/ })
    .waitFor();
  await contrast();
  const more = page.getByRole("button", { name: "More", exact: true });
  const centres = await more.evaluate((button) => {
    const centre = (selector) => {
      const bounds = button.querySelector(selector).getBoundingClientRect();
      return bounds.top + bounds.height / 2;
    };
    return Math.abs(centre("span") - centre("svg"));
  });
  assert.ok(centres < 1, "More label and chevron share a vertical centre");
  await more.click();
  assert.equal(await more.getAttribute("aria-expanded"), "true");
  assert.equal(
    await more.locator("path").getAttribute("transform"),
    "rotate(180 6 6)",
  );
  await page.getByRole("button", { name: "Use dark theme" }).click();
  await contrast();
  await page.getByRole("button", { name: "More", exact: true }).click();
  await page.getByRole("button", { name: "Use light theme" }).click();
  await contrast();
  await snapshot("opening-desktop");
  const paper = page.locator("#paper"),
    dock = page.locator("[data-reader-scroll=dock]");
  const viewMenu = page.getByRole("tablist", { name: "Passage views" });
  assert.equal(await viewMenu.getByRole("tab").count(), 4);
  assert.equal(
    await paper.getByRole("tablist", { name: "Passage views" }).count(),
    1,
  );
  assert.equal(await dock.getByRole("tablist").count(), 0);
  const questions = dock.getByRole("region", {
    name: "Questions in this section",
  });
  await questions.waitFor();
  const extra = dock.getByText("Extra details", { exact: true });
  assert.equal(await dock.getByText("Expansions in this section").isVisible(), false);
  await extra.click();
  const inset = await questions.evaluate((section) => {
    const rest = section.parentElement.querySelector(".dock-provenance");
    return Math.abs(
      section.getBoundingClientRect().left - rest.getBoundingClientRect().left,
    );
  });
  assert.ok(inset < 1, "Question links share the expansion gutter");
  await dock.evaluate((el) => (el.scrollTop = 120));
  assert.ok((await dock.evaluate((el) => el.scrollTop)) > 65);
  assert.equal(await paper.evaluate((el) => el.scrollTop), 0);
  const openingPaper = await paper.boundingBox();
  await page.mouse.move(openingPaper.x + 12, openingPaper.height * 0.5);
  await page.mouse.wheel(0, 145);
  await page.waitForFunction(
    () => document.getElementById("paper").scrollTop > 75,
  );
  assert.equal(await page.evaluate(() => window.scrollY), 0);
  await page.locator('[data-manuscript-part="sec-sum"]').evaluate((el) => {
    const paper = el.closest("#paper"),
      bar = paper.querySelector(".paper-tools");
    paper.scrollTop +=
      el.getBoundingClientRect().top - bar.getBoundingClientRect().bottom - 4;
  });
  await page.waitForURL(/#\/read\/sec-sum$/);
  assert.equal(await page.evaluate(() => window.scrollY), 0);
  await page.waitForFunction(
    () => document.querySelector("#paper").scrollTop > 1000,
  );
  const header = await page.locator(".masthead").boundingBox();
  assert.ok(header.y >= 0 && header.y < 2);
  const positions = await dock.evaluate(async (el) => {
    const paper = document.getElementById("paper");
    const heading = paper.querySelector('[data-manuscript-part="sec-sum"]');
    const offset = paper.scrollTop;
    const top = heading.getBoundingClientRect().top;
    el.scrollTop = 100;
    const immediateOffset = paper.scrollTop;
    await new Promise(requestAnimationFrame);
    await new Promise(requestAnimationFrame);
    // Browser scroll anchoring may compensate for a late font or formula.
    // The printed line must stay at the same spot in the viewport.
    return {
      offset,
      immediateOffset,
      top,
      after: heading.getBoundingClientRect().top,
    };
  });
  assert.equal(positions.immediateOffset, positions.offset);
  assert.ok(
    Math.abs(positions.after - positions.top) <= 1,
    JSON.stringify(positions),
  );
  await page.keyboard.press("3");
  await page.getByRole("tab", { name: "Sources", selected: true }).waitFor();
  await page.keyboard.press("2");
  await page.getByRole("tab", { name: "Map", selected: true }).waitFor();
  await page.keyboard.press("4");
  await page.getByRole("tab", { name: "Compare", selected: true }).waitFor();
  await page.keyboard.press("1");
  await page.getByRole("tab", { name: "Context", selected: true }).waitFor();
  await page.keyboard.press("/");
  await page
    .getByRole("combobox", { name: "Search the paper, notes and maps" })
    .waitFor();
  await page.keyboard.press("Escape");
  await page.goto(base.href + "#/read/sec-box");
  await page.waitForFunction(
    () =>
      document
        .querySelector("[data-manuscript-part=sec-box]")
        .getBoundingClientRect().top < 170,
  );
  await paper.evaluate((el) => (el.scrollTop += 145));
  const returnPosition = await paper.evaluate((el) => el.scrollTop);
  await page.getByRole("link", { name: "Proof maps", exact: true }).click();
  await page.waitForURL(/#map$/);
  await page.goBack();
  await page.waitForFunction(
    (top) => Math.abs(document.getElementById("paper").scrollTop - top) < 4,
    returnPosition,
  );
  await page.goto(base.href + "#/read/sec-list");
  const detail = paper.locator('button[data-anchor="at-intro-gram"]');
  await detail.scrollIntoViewIfNeeded();
  await detail.click();
  await page.mouse.move(5, 10);
  const marginExpansion = page.locator(".rail-expansion");
  await marginExpansion.locator('[data-document="intro-gram"]').waitFor();
  assert.equal(await page.locator(".expansion-tether").count(), 0);
  assert.equal(await detail.getAttribute("aria-expanded"), "true");
  await paper
    .locator(".expansion-source")
    .filter({ has: page.locator('button[data-anchor="at-intro-gram"]') })
    .waitFor();
  assert.equal(await paper.locator("[data-expansion]").count(), 0);
  await page.waitForFunction(() => {
    const pane = document.getElementById("desktop-companion");
    const map = pane?.querySelector(".summary .m-proof-overview .map-canvas");
    return map && map.getBoundingClientRect().bottom <= pane.getBoundingClientRect().bottom;
  });
  await paper.evaluate((el) => (el.scrollTop = 0));
  await marginExpansion.getByRole("button", { name: "Source in paper" }).click();
  await page.waitForFunction(() => {
    const mark = document.querySelector('button[data-anchor="at-intro-gram"]');
    const controls = document.querySelector("#paper .paper-tools");
    if (!mark || !controls) return false;
    const bounds = mark.getBoundingClientRect();
    return (
      bounds.top >= controls.getBoundingClientRect().bottom &&
      bounds.bottom <= document.getElementById("paper").getBoundingClientRect().bottom
    );
  });
  assert.ok(await detail.evaluate((el) => el === document.activeElement));
  assert.equal(await page.evaluate(() => window.scrollY), 0);
  await snapshot("expansion-beside-paper");
  await marginExpansion.getByRole("button", { name: "Close expansion" }).click();
  await marginExpansion.waitFor({ state: "detached" });
  assert.ok(await detail.evaluate((el) => el === document.activeElement));
  const sample = index.sections.find((s) => s.id === "sec-landau");
  const data = await readFile(sample.file);
  const expInfo = index.expansions.find(
    (e) => e.section === sample.id && e.count.notes && e.count.ties,
  );
  assert.ok(expInfo, "a nested, annotated expansion is available");
  const exp = await readFile(expInfo.file);
  const [anchor, items] = Object.entries(exp.anchors).find(([, a]) =>
    a.records.some((id) => exp.records[id].kind === "ties"),
  );
  const rid = items.records.find((id) => exp.records[id].kind === "ties");
  const address =
    base.href +
    "#/read/" +
    sample.id +
    "?" +
    new URLSearchParams({
      expansion: exp.id,
      owner: exp.id,
      anchor,
      record: rid,
    });
  await page.goto(address);
  const evidence = page.locator('.right-rail [data-record="' + rid + '"]');
  await evidence.waitFor();
  const searchButton = page.getByRole("button", { name: "Search the reader" });
  const search = page.getByRole("combobox", {
    name: "Search the paper, notes and maps",
  });
  await searchButton.click();
  await search.waitFor();
  await page.keyboard.press("Escape");
  await search.waitFor({ state: "detached" });
  assert.equal(page.url(), address);
  assert.ok(await evidence.isVisible());
  assert.ok(await searchButton.evaluate((el) => el === document.activeElement));
  await snapshot("expanded-desktop");
  // The wide layout gives the independently scrolling expansion and
  // companion room to show the graph and several lines of Lean together.
  await page.setViewportSize({ width: 2560, height: 900 });
  await page.locator(".read.reader[data-columns]").waitFor();
  await evidence.locator("[data-inline-line]").first().waitFor();
  await evidence.locator(".lg__subject").waitFor();
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(
    (count) =>
      document.querySelectorAll("#paper [data-document]").length >= count,
    index.sections.length,
  );
  await marginExpansion.locator('[data-document="' + exp.id + '"]').waitFor();
  const expansionPlace = await marginExpansion.evaluate((el) => {
    el.scrollTop = Math.min(80, el.scrollHeight - el.clientHeight);
    return el.scrollTop;
  });
  assert.ok(expansionPlace > 15, "The expansion has independent reading room");
  const anchoredPlace = await paper.evaluate((el) => el.scrollTop);
  const column = await paper.boundingBox();
  await page.mouse.move(column.x + 10, column.y + column.height * 0.55);
  await page.mouse.wheel(0, 135);
  await page.waitForFunction(
    (top) => Math.abs(document.getElementById("paper").scrollTop - top) >= 100,
    anchoredPlace,
  );
  await page.evaluate(async () => {
    for (let i = 0; i < 3; i++) await new Promise(requestAnimationFrame);
  });
  const selectedPlace = await paper.evaluate((el) => el.scrollTop);
  const source = evidence.locator(".inline-lean__source");
  const sourcePlace = await source.evaluate((el) => {
    el.scrollTop = 75;
    return el.scrollTop;
  });
  assert.ok(sourcePlace > 40, "The Lean preview has an independent reading position");
  await page.getByRole("link", { name: "Proof maps", exact: true }).click();
  await page.getByRole("button", { name: /Back to paper/ }).click();
  await page.waitForURL(address);
  await page.waitForFunction(
    (expected) =>
      Math.abs(document.getElementById("paper").scrollTop - expected) < 3,
    selectedPlace,
  );
  await page.waitForFunction(
    (expected) =>
      Math.abs(
        (document.querySelector(".right-rail .inline-lean__source")
          ?.scrollTop ?? -500) - expected,
      ) < 3,
    sourcePlace,
  );
  await page.waitForFunction(
    (expected) =>
      Math.abs(
        (document.querySelector(".rail-expansion")?.scrollTop ?? -500) - expected,
      ) < 3,
    expansionPlace,
  );
  assert.ok(
    (
      await evidence
        .locator(".inline-lean__pin")
        .getAttribute("href")
    ).includes("#L"),
  );
  await evidence.getByRole("link", { name: "Open Lean source" }).click();
  await page
    .getByRole("dialog", { name: "Annotated Lean" })
    .locator("[data-lean-line]")
    .first()
    .waitFor();
  await snapshot("annotated-lean");
  await page.keyboard.press("Escape");
  await page.waitForURL(address);
  await page
    .getByRole("dialog", { name: "Annotated Lean" })
    .waitFor({ state: "detached" });
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.locator("#paper").focus();
  await page.keyboard.press("?");
  const tour = page.locator('[data-tour-step="1"]:not([inert])');
  await tour.waitFor();
  await tour.getByRole("button", { name: "Next" }).click();
  await page.locator('[data-tour-step="2"]:not([inert])').waitFor();
  await page.keyboard.press("Escape");
  await page.waitForURL(address);
  await evidence.waitFor();
  const manual = page.getByRole("button", { name: /^Manual: the pane stays/ });
  assert.equal(await manual.getAttribute("aria-pressed"), "true");
  await page
    .getByRole("button", { name: /^Auto select: the pane follows/ })
    .click();
  await page
    .locator(
      '.mode-switch__side[aria-label^="Auto select:"][aria-pressed="true"]',
    )
    .waitFor();
  await page
    .locator('[data-document="sec-landau"] .topic-phrase[data-topic-anchor]')
    .first()
    .hover();
  await page.locator(".right-rail .evidence-panel").waitFor();
  const followed = paper.locator('.topic-phrase[data-reading="following"]').first();
  await followed.waitFor();
  assert.equal(
    await followed.evaluate((el) => getComputedStyle(el).getPropertyValue("--anchor-rule").trim()),
    "2px",
  );
  await manual.click();
  await page
    .locator('.mode-switch__side[aria-label^="Manual:"][aria-pressed="true"]')
    .waitFor();
  await page.waitForURL(/anchor=/);
  const pinnedAnchor = new URLSearchParams(new URL(page.url()).hash.split("?")[1]).get("anchor");
  await paper.locator(`[data-reading="pinned"]:is([data-topic-anchor="${pinnedAnchor}"], [data-topic-anchors~="${pinnedAnchor}"])`).first().waitFor();
  const contentsToggle = page.getByRole("button", { name: "Contents and topics" });
  assert.equal(await contentsToggle.getAttribute("aria-expanded"), "true");
  const topicKeys = page
    .getByRole("group", { name: "Filter by mathematical topic" })
    .getByRole("button");
  await topicKeys.first().waitFor();
  assert.equal(await topicKeys.count(), 6);
  await topicKeys.first().click();
  assert.equal(await topicKeys.first().getAttribute("aria-pressed"), "true");
  await snapshot("contents-and-topics");
  await contentsToggle.click();
  await page.locator("#contents-rail").waitFor({ state: "hidden" });
  await contentsToggle.click();
  await page.locator("#contents-rail").waitFor();
  await page.goto(address);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload();
  const inline = page.locator('.insert--evidence [data-record="' + rid + '"]');
  await inline.waitFor();
  assert.equal(await marginExpansion.count(), 0);
  await paper.locator('[data-expansion="' + exp.id + '"]').waitFor();
  await inline.scrollIntoViewIfNeeded();
  await snapshot("nested-evidence-mobile");
  await page.getByRole("tab", { name: "Compare" }).click();
  const sheet = page.getByRole("dialog", { name: "Passage companion" });
  await sheet.getByRole("tab", { name: "Compare", selected: true }).waitFor();
  await page.keyboard.press("3");
  await sheet.getByRole("tab", { name: "Sources", selected: true }).waitFor();
  await sheet.getByRole("button", { name: "Close Passage companion" }).click();
  await sheet.waitFor({ state: "detached" });
  await inline.waitFor();
  assert.equal(
    await page.evaluate(() => document.documentElement.scrollWidth),
    390,
  );
  await page.goto(base.href + "#/read/" + sample.id);
  await page.getByRole("button", { name: "Next marked passage" }).click();
  await page.waitForURL(/anchor=/);
  const marked = page.url();
  await page.getByRole("button", { name: "Next marked passage" }).focus();
  await page.keyboard.press("ArrowRight");
  await page.waitForURL(
    (url) => url.href !== marked && url.hash.includes("anchor="),
  );
  await page.getByRole("button", { name: "Previous marked passage" }).click();
  await page.waitForURL(marked);
  await page.getByRole("button", { name: "Contents and topics" }).click();
  const quiet = page
    .getByRole("dialog")
    .getByRole("button", { name: "Quiet reading" });
  await quiet.click();
  await page.locator(".read[data-quiet]").waitFor({ state: "attached" });
  await page.reload();
  await quiet.waitFor();
  assert.equal(await quiet.getAttribute("aria-pressed"), "true");
  await quiet.click();
  await page.keyboard.press("Escape");
  await page.getByRole("button", { name: "More", exact: true }).click();
  await page.getByRole("link", { name: "Questions", exact: true }).click();
  const findQuestion = page.getByRole("searchbox", {
    name: "Search questions and answers",
  });
  await findQuestion.fill("Landau");
  const qUrl = page.url();
  await findQuestion.press("ArrowRight");
  assert.equal(page.url(), qUrl);
  await page.locator(".q-index a").first().click();
  await page.locator(".q-answer").waitFor();
  await page.goto(base.href + "#/read/" + sample.id);
  const [printed, g] = Object.entries(data.anchors).find(([, a]) =>
    a.records.some((id) => data.records[id].kind === "literature_ties"),
  );
  const r = g.records.find((id) => data.records[id].kind === "literature_ties");
  await page.getByRole("button", { name: "Contents and topics" }).click();
  await page.getByRole("link", { name: /Browse this section/ }).click();
  await page.getByRole("searchbox").fill(r);
  await page.locator(".passage-index a").click();
  await page.locator('.insert--evidence [data-record="' + r + '"]').waitFor();
  assert.equal(
    new URLSearchParams(page.url().split("?")[1]).get("anchor"),
    printed,
  );
  await page
    .getByRole("button", { name: "Close evidence", exact: true })
    .first()
    .click();
  await page.getByRole("button", { name: "More", exact: true }).click();
  await page.getByRole("link", { name: "Reading guide", exact: true }).click();
  await page.getByRole("link", { name: "Glossary", exact: true }).click();
  await page.getByRole("searchbox").fill("von Mangoldt");
  await page
    .locator(".reader-guide a[href*='term=']")
    .filter({ hasText: /von Mangoldt/i })
    .first()
    .click();
  await page.locator(".reader-guide math").first().waitFor();
  await page
    .getByRole("link", { name: /Full record/ })
    .filter({ visible: true })
    .first()
    .click();
  await page.waitForURL(/#archive/);
  await page.goBack();
  await page.locator("dialog[open] .guide-tabs").waitFor();
  await page.keyboard.press("Escape");
  await page.getByRole("button", { name: "More", exact: true }).click();
  await page.getByRole("button", { name: "Use dark theme" }).click();
  await page.getByRole("link", { name: "Proof maps", exact: true }).click();
  const mapNav = page.getByRole("navigation", {
    name: "Proof maps",
    exact: true,
  });
  for (const name of ["Argument", "Proof map", "Evidence"]) {
    await mapNav.getByRole("link", { name, exact: true }).click();
    await page.locator(".m-page .lg, .m-page .map-canvas").first().waitFor();
    assert.equal(
      await page.evaluate(() => document.documentElement.scrollWidth),
      390,
    );
  }
  await snapshot("evidence-map-phone");
  await page.keyboard.press("Control+k");
  await search.fill("LFunction_ne_zero_of_half_lt_re");
  await page
    .getByRole("option", { name: /Lean comparison/i })
    .first()
    .click();
  await page.waitForURL(/#\/read\/.+record=/);
  await page.locator(".insert--evidence .record").waitFor();
  const readingAddress = page.url();
  await searchButton.click();
  await search.waitFor();
  await search.press("Shift+Tab");
  const lastScope = page.getByRole("group", { name: "Search within" })
    .getByRole("button", { name: "Lean", exact: true });
  assert.ok(await lastScope.evaluate((el) => el === document.activeElement));
  await page.keyboard.press("Tab");
  assert.ok(await search.evaluate((el) => el === document.activeElement));
  await search.fill("an unmatched search phrase");
  await page.keyboard.press("Escape");
  await search.waitFor({ state: "detached" });
  assert.equal(page.url(), readingAddress);
  assert.ok(await searchButton.evaluate((el) => el === document.activeElement));
  await searchButton.click();
  await page.getByRole("button", { name: "Close search" }).click();
  await search.waitFor({ state: "detached" });
  assert.ok(await searchButton.evaluate((el) => el === document.activeElement));
  await page.setViewportSize({ width: 320, height: 700 });
  await page.goto(base.href);
  await page.locator(".title-page .prose").waitFor();
  await snapshot("opening-phone-dark");
  assert.equal(
    await page.evaluate(() => document.documentElement.scrollWidth),
    320,
  );
  for (const url of Object.values(index.documents).filter(
    (u) => !/^https?:/.test(u),
  )) {
    const response = await page.request.get(new URL(url, base).href);
    assert.ok(response.ok(), url + " returned " + response.status());
    assert.equal((await response.body()).subarray(0, 5).toString(), "%PDF-");
  }
  const widePage = await browser.newPage({
    viewport: { width: 2560, height: 1236 },
    colorScheme: "dark",
    reducedMotion: "reduce",
  });
  widePage.on("pageerror", (e) => errors.push(e.message));
  await widePage.goto(base.href + "#/read/sec-list?owner=sec-list&anchor=at-intro-gram");
  const intro = widePage.locator('#paper [data-document="sec-list"]');
  const visibleSource = intro.locator('button[data-anchor="at-intro-gram"]');
  await visibleSource.waitFor({ state: "attached" });
  await widePage.evaluate(() => document.fonts.ready);
  await visibleSource.evaluate((el) => {
    const paper = el.closest("#paper");
    paper.scrollTop += el.getBoundingClientRect().top - innerHeight / 2;
  });
  const margin = widePage.locator(".margin-detail");
  await margin.getByText("Positive Gram determinants for independent families").waitFor();
  await margin.locator(".margin-detail__lead").waitFor();
  const gutter = await margin.evaluate((el) => {
    const text = document.querySelector('#paper [data-document="sec-list"]').getBoundingClientRect();
    const paper = document.getElementById("paper").getBoundingClientRect();
    const card = el.getBoundingClientRect();
    return [card.left - text.right, paper.right - card.right];
  });
  assert.ok(gutter.every((gap) => gap >= 8), "The detail sits inside unused paper space");
  assert.ok(!widePage.url().includes("expansion="));
  await margin.getByRole("button", { name: "Hide this margin detail" }).click();
  await margin.waitFor({ state: "hidden" });
  await visibleSource.click();
  await widePage.locator('[data-expansion="intro-gram"] [data-document]').waitFor();
  const threeColumns = widePage.locator(".read.reader[data-columns]");
  await threeColumns.waitFor();
  const openLayout = await widePage.evaluate(() => {
    const rect = (selector) => document.querySelector(selector).getBoundingClientRect();
    const text = rect('#paper [data-document="sec-list"]');
    const detail = rect('[data-reader-scroll="expansion"]');
    const evidence = rect("#desktop-companion");
    const contents = rect("#contents-rail");
    return {
      paperInset: text.left - contents.right,
      expansionWidth: detail.width,
      companionWidth: evidence.width,
      bothFullHeight: detail.height > innerHeight * 0.9 && evidence.height === detail.height,
      ordered: text.right < detail.left && detail.right <= evidence.left + 1,
    };
  });
  assert.ok(openLayout.paperInset < 65 && openLayout.expansionWidth >= 480);
  assert.ok(openLayout.companionWidth >= 420 && openLayout.bothFullHeight && openLayout.ordered);
  const markedFocus = intro.locator('[data-topic-anchor="at-intro-gram"][data-reading="pinned"]').first();
  await markedFocus.waitFor({ state: "attached" });
  assert.ok(await markedFocus.evaluate((el) => {
    const style = getComputedStyle(el);
    const sample = document.createElement("span");
    sample.style.backgroundColor = "var(--pin-wash)";
    el.append(sample);
    const matches = style.backgroundColor === getComputedStyle(sample).backgroundColor;
    sample.remove();
    return matches && style.getPropertyValue("--anchor-rule").trim() === "2px";
  }), "The selected passage uses the reader's amber wash");
  await widePage.setViewportSize({ width: 1440, height: 790 });
  await threeColumns.waitFor({ state: "detached" });
  await widePage.locator('.rail-expansion [data-document="intro-gram"]').waitFor();
  await widePage.setViewportSize({ width: 2560, height: 1236 });
  await threeColumns.waitFor();
  await visibleSource.scrollIntoViewIfNeeded();
  assert.equal(await visibleSource.getAttribute("aria-expanded"), "true");
  await widePage.getByRole("button", { name: "Close expansion" }).click();
  await widePage.locator(".paper-tools .quiet").click();
  await margin.waitFor({ state: "hidden" });
  await widePage.locator(".paper-tools .quiet").click();
  await widePage.setViewportSize({ width: 1440, height: 790 });
  await margin.waitFor({ state: "hidden" });
  await widePage.close();
  const linked = await browser.newPage({ viewport: { width: 1440, height: 790 } });
  let allowTopics;
  const topicsReady = new Promise((resolve) => { allowTopics = resolve; });
  await linked.route("**/data/topics.json", async (route) => {
    await topicsReady;
    await route.continue();
  });
  await linked.goto(
    base.href + "#/read/sec-landau?owner=sec-landau&anchor=at-02-n002&record=02-n002",
    { waitUntil: "domcontentloaded" },
  );
  await linked.locator('.right-rail [data-record="02-n002"]').waitFor();
  allowTopics();
  await linked.locator('#paper [data-topic-anchor="at-02-n002"][data-reading="pinned"]')
    .first()
    .waitFor({ state: "attached" });
  await linked.close();
  assert.deepEqual(errors, []);
  console.log(
    "Continuous manuscript, independent scrolling, numbered passage tabs, mobile pane sheet, linked expansions, margin detail, source highlighting, exact history, topics, Auto/Manual, contrast, passage arrows, quiet mode, questions, tour, Lean, PDFs, search and maps passed.",
  );
} catch (error) {
  console.error(
    "Reader location at failure",
    page.url(),
    await page
      .locator("dialog[open]")
      .allTextContents()
      .then((t) => t.map((s) => s.slice(0, 220))),
  );
  throw error;
} finally {
  await browser.close();
}
