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
async function tabPositions() {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  try {
    await page.goto(new URL(
      "#/read/sec-box?expansion=box-fourth-power-average&owner=sec-box&anchor=at-02-n026&record=02-n026",
      base,
    ).href);
    const dock = page.locator("#desktop-companion");
    const tab = (name) => page.getByRole("tab", { name, exact: true, selected: true });
    const graph = await dock.locator('[data-record="02-n026"] .lg__world').elementHandle();
    await page.evaluate(() => document.fonts.ready);
    const paper = page.locator("#paper");
    const paperTop = await paper.evaluate((el) => el.scrollTop);
    const dockTop = await dock.evaluate((el) => {
      el.scrollTop = 230;
      return el.scrollTop;
    });
    assert.ok(dockTop > 180, "the Context tab has a distinct reading position");
    const map = page.getByRole("tab", { name: "Map", exact: true });
    const box = await map.boundingBox();
    await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
    await tab("Map").waitFor();
    assert.equal(await dock.evaluate((el) => el.scrollTop), 0);
    assert.ok(await graph.evaluate((el) => el.isConnected), "Context and Map share the same diagram");
    await graph.dispose();
    await page.keyboard.press("ArrowRight");
    await tab("Sources").waitFor();
    await page.keyboard.press("4");
    await tab("Compare").waitFor();
    assert.ok(await tab("Compare").evaluate((el) => el === document.activeElement));
    await page.keyboard.press("1");
    await tab("Context").waitFor();
    await page.waitForFunction((top) =>
      Math.abs(document.getElementById("desktop-companion").scrollTop - top) <= 2,
      dockTop,
    );
    assert.ok(await tab("Context").evaluate((el) => el === document.activeElement));
    assert.ok(Math.abs(await paper.evaluate((el) => el.scrollTop) - paperTop) <= 2);
    assert.equal(await dock.locator('[data-record="02-n026"]').count(), 1);
    const details = dock.locator("details[data-dock-layer=details]");
    for (const name of ["Context", "Map", "Sources", "Compare"]) {
      await page.getByRole("tab", { name, exact: true }).click();
      await tab(name).waitFor();
      const toggle = details.getByText("Extra details", { exact: true });
      await toggle.waitFor();
      const permalink = details.getByRole("link", { name: "Permalink" });
      assert.equal(await permalink.count(), 0);
      assert.equal(await dock.getByRole("button", { name: "Copy link" }).count(), 0);
      await toggle.click();
      await permalink.waitFor();
      assert.match(await permalink.getAttribute("href"), /anchor=at-02-n026\b/);
      await details.getByRole("button", { name: "Copy link" }).waitFor();
      await toggle.click();
      assert.equal(await permalink.count(), 0);
    }
    console.log("1920×1080: the right-panel tabs restore their scroll position without moving the paper.");
  } finally {
    await page.close();
  }
}
async function passageDetails() {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  try {
    await page.goto(new URL("#/read/sec-sum?anchor=at-02-n012&record=02-n012", base).href);
    const dock = page.locator("#desktop-companion");
    const question = dock.getByText(/What does one smoothed term contribute to the transform/);
    await question.waitFor();
    await dock.getByRole("link", { name: "Open Lean source" }).waitFor();
    const details = dock.locator("details[data-dock-layer=details]");
    const pinned = details.getByRole("link", { name: /^Pinned file/ });
    const expansion = details.getByRole("button", { name: /Splitting, nonprincipal twists/ });
    const toggle = details.getByText("Extra details", { exact: true });
    assert.equal(await pinned.count(), 0);
    assert.equal(await expansion.count(), 0);
    assert.equal(await dock.getByRole("link", { name: /^Browse \d+ answers?/ }).count(), 0);
    await question.click();
    assert.equal(await question.locator("xpath=ancestor::details[1]").getAttribute("open"), "");
    await question.click();
    await toggle.press("Enter");
    await expansion.waitFor();
    await pinned.waitFor();
    await details.getByRole("heading", { name: "Sources and comparisons" }).waitFor();
    await toggle.press("Enter");
    assert.equal(await pinned.count(), 0);
    assert.equal(await expansion.count(), 0);
  } finally {
    await page.close();
  }
}
async function fittedCompanion(dock) {
  return dock.evaluate(async (node) => {
    for (let frame = 0; frame < 4; frame++) await new Promise(requestAnimationFrame);
    const graph = node.querySelector(".lg");
    const canvas = graph.getBoundingClientRect();
    const drawing = graph.querySelector(".lg__world").getBoundingClientRect();
    const cards = [...graph.querySelectorAll(".lg__card")];
    const lean = node.querySelector(".inline-lean__source").getBoundingClientRect();
    return {
      canvas: canvas.height,
      padding: canvas.height - drawing.height,
      bottom: canvas.bottom,
      cards: cards.length,
      fitted: cards.filter((card) => {
        const {left, top, right, bottom} = card.getBoundingClientRect();
        return left >= canvas.left - 1 && right <= canvas.right + 1 &&
          top >= canvas.top - 1 && bottom <= canvas.bottom + 1;
      }).length,
      lean: lean.height,
    };
  });
}
async function stablePreview(page, dock, id) {
  const selector = '.lg__card[data-claim="' + id + '"]';
  const card = dock.locator(selector);
  const lit = dock.locator(selector + "[data-lit]");
  await card.scrollIntoViewIfNeeded();
  const box = await card.boundingBox();
  assert.ok(box, "The linked card is painted");
  const x = box.x + box.width / 2;
  const y = box.y + box.height / 2;
  const snapshot = () => card.evaluate((node, { x, y }) => {
    const canvas = node.closest(".lg");
    const bounds = canvas.getBoundingClientRect();
    return {
      y: bounds.y,
      height: bounds.height,
      transform: canvas.querySelector(".lg__world").style.transform,
      hit: document.elementFromPoint(x, y)?.closest(".lg__card")?.dataset.claim,
    };
  }, { x, y });
  const idle = await snapshot();
  assert.equal(idle.hit, id);
  await page.mouse.move(x, y);
  await lit.waitFor();
  const caption = dock.locator(".local-map__note > p[data-on]");
  await caption.waitFor();
  assert.ok((await caption.innerText()).length > (await card.innerText()).length + 4);
  const samples = await card.evaluate(async (node, { x, y }) => {
    const canvas = node.closest(".lg");
    const world = canvas.querySelector(".lg__world");
    const rows = [];
    const start = performance.now();
    do {
      await new Promise(requestAnimationFrame);
      const bounds = canvas.getBoundingClientRect();
      rows.push({
        y: bounds.y,
        height: bounds.height,
        transform: world.style.transform,
        hit: document.elementFromPoint(x, y)?.closest(".lg__card")?.dataset.claim,
      });
    } while (performance.now() - start < 550);
    return rows;
  }, { x, y });
  assert.ok(samples.length >= 2);
  for (const sample of samples) assert.deepEqual(sample, idle, id);
  assert.notEqual(await card.getAttribute("data-lit"), null);
  await page.mouse.move(5, 10);
  await lit.waitFor({ state: "detached" });
  await card.evaluate((node) => node.focus({ preventScroll: true }));
  assert.notEqual(await card.getAttribute("data-lit"), null);
  assert.deepEqual(await snapshot(), idle, "Keyboard focus keeps the graph still");
  await card.blur();
}
try {
  await tabPositions();
  await passageDetails();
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
    const noteMath = lead.locator("math");
    assert.ok((await noteMath.count()) > 0);
    assert.equal(
      await lead.locator('math[data-math-renderer="katex"]').count(),
      await noteMath.count(),
      "The rendered passage annotation uses KaTeX for every formula",
    );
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
      const scroller = el.querySelector(".inline-lean__source");
      const rect = scroller.getBoundingClientRect();
      const line = el
        .querySelector("[data-inline-line]")
        .getBoundingClientRect();
      return {
        ordered:
          follows(annotation, lean) &&
          follows(lean, map) &&
          follows(map, details),
        annotationEnd: annotation.getBoundingClientRect().bottom,
        sourceStart: rect.top,
        sourceEnd: rect.bottom,
        graphStart: map.getBoundingClientRect().top,
        totalCards: map.querySelectorAll(".lg__card").length,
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
    assert.ok(measurements.annotationEnd < measurements.sourceStart);
    assert.ok(measurements.sourceEnd < measurements.graphStart);
    assert.match(await lead.innerText(), /fixes the sign of its residue/);
    assert.equal(
      await lead.getByRole("button", { name: "Show full annotation" }).count(),
      0,
    );
    assert.equal(measurements.overflow, false);
    if (!phone) {
      assert.equal(
        measurements.graphOnScreen,
        measurements.totalCards,
        JSON.stringify(measurements),
      );
      assert.ok(measurements.codeVisible, JSON.stringify(measurements));
      assert.ok(
        measurements.visibleLines.length >= 2,
        "Sparse Landau graph must leave at least two complete source lines in view: " +
          JSON.stringify(measurements),
      );
      assert.ok(measurements.canvasHeight < 175, JSON.stringify(measurements));
    }
    if (width === 1366) {
      await stablePreview(page, selected, "thm:criterion");
      const compact = await fittedCompanion(selected);
      await page.setViewportSize({ width, height: 970 });
      const tall = await fittedCompanion(selected);
      assert.equal(tall.fitted, tall.cards);
      assert.equal(tall.canvas, compact.canvas, "Extra height does not inflate an already fitted graph");
      assert.ok(tall.lean > compact.lean + 100, "The spare height goes to Lean");
      assert.ok(tall.padding <= 28, "The graph keeps only its camera margin");
      await page.setViewportSize({ width, height });
      await fittedCompanion(selected);
    }
    if (phone) {
      await page.setViewportSize({ width: 320, height });
      const compact = await fittedCompanion(selected);
      assert.equal(compact.fitted, compact.cards, "Every graph card fits a narrow phone");
      await page.setViewportSize({ width, height });
    }
    if (!phone) {
      const canScroll = await selected
        .locator(".inline-lean__source")
        .evaluate((source) => source.scrollHeight > source.clientHeight + 3);
      if (canScroll) {
        const topBefore = await lead.evaluate(
          (note) => note.getBoundingClientRect().top,
        );
        const source = selected.locator(".inline-lean__source");
        await source.evaluate((el) => (el.scrollTop = el.scrollHeight));
        const end = source.locator("[data-inline-line]").last();
        assert.ok(
          await end.evaluate(
            (el) =>
              el.getBoundingClientRect().bottom <=
              el.closest(".inline-lean__source").getBoundingClientRect().bottom,
          ),
        );
        assert.equal(
          await lead.evaluate((note) => note.getBoundingClientRect().top),
          topBefore,
        );
        await source.evaluate((el) => (el.scrollTop = 0));
      }
    }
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
    await selected.getByRole("link", { name: "Open Lean source" }).click();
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
          .querySelector(".inline-lean__source")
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
      await dense.getByRole("link", { name: "Open Lean source" }).waitFor();
      assert.equal(stats.cards, 6, "The busy graph takes priority over the code preview");
      assert.ok(
        stats.canvas > measurements.canvasHeight,
        "Graph height must respond to its own content",
      );
      if (width === 1366) {
        await stablePreview(page, dense, "anchor:step:15");
        await page.setViewportSize({ width, height: 675 });
        const tight = await fittedCompanion(dense);
        assert.equal(tight.fitted, tight.cards);
        assert.ok(tight.bottom <= 676, "The complete dense graph stays above the fold");
        await page.setViewportSize({ width, height });
      }
      if (shots)
        await page.screenshot({ path: join(shots, `after-busy-${width}.png`) });
      console.log(
        `${width}×${height}: ${measurements.visibleLines.length} complete Landau lines, ${measurements.canvasHeight}px canvas. The busier example shows ${stats.lines} complete lines and ${stats.cards} cards.`,
      );
    }
    if (width === 1366) {
      await page.setViewportSize({ width, height: 675 });
      await page.goto(new URL(
        "#/read/sec-sum?anchor=at-02-n013&record=02-n013",
        base,
      ).href);
      const centring = page.locator('.right-rail .passage-dock[data-record="02-n013"]');
      await centring.locator(".lg__card").nth(5).waitFor();
      await centring.getByRole("link", { name: "Open Lean source" }).waitFor();
      const tight = await fittedCompanion(centring);
      assert.equal(tight.fitted, tight.cards);
      assert.ok(tight.bottom <= 676, "The complete graph takes priority over code");
      assert.equal(tight.lean, 0, "A clipped line is replaced by access to the full source");
      assert.deepEqual(await fittedCompanion(centring), tight, "The resized pane settles");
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
