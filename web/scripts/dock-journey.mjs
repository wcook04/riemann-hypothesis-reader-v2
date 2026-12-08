/** Check the same Landau passage in the desktop Context pane and the phone inset. */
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
    const expansion = dock.getByRole("button", { name: /Splitting, nonprincipal twists/ });
    const toggle = details.getByText("Extra details", { exact: true });
    assert.equal(await pinned.count(), 0);
    await expansion.waitFor();
    assert.equal(await dock.getByRole("link", { name: /^Browse \d+ answers?/ }).count(), 0);
    await question.click();
    assert.equal(await question.locator("xpath=ancestor::details[1]").getAttribute("open"), "");
    await question.click();
    await toggle.press("Enter");
    await pinned.waitFor();
    await details.getByRole("heading", { name: "Sources and comparisons" }).waitFor();
    await toggle.press("Enter");
    assert.equal(await pinned.count(), 0);
    await expansion.waitFor();
  } finally {
    await page.close();
  }
}
async function multipleDeclarations() {
  const page = await browser.newPage({ viewport: { width: 2560, height: 1320 } });
  try {
    await page.goto(new URL("#/read/sec-list?anchor=at-01-n002&record=01-n002", base).href);
    const dock = page.locator("#desktop-companion [data-dock-layer=lean]");
    await dock.locator('[data-inline-lean="New.primeRemainder"]').waitFor();
    const second = dock.locator('[data-lean-declaration="New.re_logDerivMean_one_eq_add_re_logDeriv"]');
    const related = dock.getByText("Related Lean declarations", { exact: true });
    await related.waitFor();
    assert.equal(await second.isVisible(), false);
    assert.equal(await dock.getByRole("link", { name: "Open Lean source" }).isVisible(), true);
    await related.press("Enter");
    await second.waitFor();
    assert.equal(await second.locator("p").count(), 0);
    assert.equal(await dock.locator("select").count(), 0);
    assert.equal(await dock.locator('[data-lean-declaration="New.primeRemainder"]').count(), 0);
    await second.getByRole("link").first().click();
    const inspector = page.getByRole("dialog", { name: "Annotated Lean" });
    await inspector.locator('[data-lean-line="151"].is-active').waitFor();
    await inspector.getByText(/the character average has a single term/).first().waitFor();
  } finally {
    await page.close();
  }
}

async function fullGraphExplanation() {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, reducedMotion: "reduce" });
  try {
    const dock = page.locator("#desktop-companion");
    await page.goto(new URL("#/read/sec-list?anchor=at-intro-analytic", base).href);
    await dock.getByText(/fix the candidate zero and its box first/).waitFor();
    await page.goto(new URL(
      "#/read/sec-list?anchor=at-01-t010&record=01-t010&expansion=abc-index-definition", base,
    ).href);
    await page.locator('[data-expansion="abc-index-definition"]')
      .getByRole("heading", { name: "The covolume comparison", exact: true }).waitFor();
    const reading = dock.getByLabel("Passage annotation and Lean source");
    const annotation = reading.locator('[data-dock-layer="annotation"]');
    await reading.locator('[data-inline-lean="New.TwistedLattice.covolumeLe_of_normSqAt_le"]').waitFor();
    assert.equal(await annotation.count(), 1);
    assert.equal(await reading.getByText(/assume that each untwisted lift/).count(), 0);
    assert.equal(await reading.getByText(/Take .*independent target forms/).count(), 0);
    const card = dock.locator(".lg__card").filter({ hasText: "Read the Gram determinant as volume" });
    await card.evaluate((el) => el.focus({ preventScroll: true }));
    const caption = dock.locator(".local-map__note > p[data-on]");
    await caption.getByText(/product-formula lower bound/).waitFor();
    assert.ok(await caption.evaluate((el) => {
      const questions = el.closest(".dock-graph").nextElementSibling;
      return el.scrollHeight <= el.clientHeight + 1 &&
        el.getBoundingClientRect().bottom <= questions.getBoundingClientRect().top;
    }), "A long graph explanation is fully laid out before the questions");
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
  await page.evaluate(() => document.fonts.ready);
  await card.scrollIntoViewIfNeeded();
  await card.evaluate(async (el) => {
    let previous;
    let stable = 0;
    for (let frame = 0; frame < 45 && stable < 8; frame++) {
      await new Promise(requestAnimationFrame);
      const { top, width, height } = el.closest(".lg").getBoundingClientRect();
      const layout = [top, width, height].join("/");
      stable = previous === layout ? stable + 1 : 0;
      previous = layout;
    }
  });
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
  assert.ok(await caption.evaluate((el) =>
    el.scrollHeight <= el.clientHeight + 1 &&
    el.getBoundingClientRect().bottom <= el.parentElement.getBoundingClientRect().bottom + 1
  ), "The whole graph explanation takes up space in the pane");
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
  await passageDetails();
  await multipleDeclarations();
  await fullGraphExplanation();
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
      await lead.locator('.katex-html[aria-hidden="true"]:visible').count(),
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
      assert.ok(tall.lean > compact.lean || await selected.locator(".inline-lean__source").evaluate(el => el.scrollHeight <= el.clientHeight + 1), "Spare height goes to Lean until the entire excerpt fits");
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
    const extra = selected.getByText("Extra details", { exact: true });
    await extra.click();
    await selected.getByRole("link", { name: "Short edition" }).waitFor();
    await extra.click();
    const previous = await selected.locator(".lg__subject").getAttribute("data-claim");
    const next = selected.locator(".lg__card:not(.lg__subject)").first();
    const claim = await next.getAttribute("data-claim");
    await next.click();
    await selected.locator(`.lg__subject[data-claim="${claim}"]`).waitFor();
    await selected.getByRole("button", { name: /Back to passage/ }).click();
    await selected.locator(`.lg__subject[data-claim="${previous}"]`).waitFor();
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
      await dense.locator(".lg").scrollIntoViewIfNeeded();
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
      assert.equal(stats.cards, 6, "The busy graph fits inside the scrolled Context pane");
      assert.ok(
        stats.canvas > measurements.canvasHeight,
        "Graph height must respond to its own content",
      );
      if (width === 1366) {
        await stablePreview(page, dense, "anchor:step:15");
        await page.setViewportSize({ width, height: 675 });
        await dense.locator(".lg").scrollIntoViewIfNeeded();
        const tight = await fittedCompanion(dense);
        assert.equal(tight.fitted, tight.cards);
        assert.ok(tight.bottom <= 676, "The complete dense graph fits in the Context viewport");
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
      assert.ok(tight.lean >= 60, "The code preview stays visible in a short Context pane");
      const paperTop = await page.locator("#paper").evaluate((el) => el.scrollTop);
      await centring.locator(".lg").scrollIntoViewIfNeeded();
      const scrolled = await fittedCompanion(centring);
      assert.equal(scrolled.fitted, scrolled.cards);
      assert.ok(scrolled.bottom <= 676, "The complete graph fits inside the scrolled Context pane");
      assert.equal(await page.locator("#paper").evaluate((el) => el.scrollTop), paperTop);
      assert.deepEqual(await fittedCompanion(centring), scrolled, "The resized pane settles");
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
      assert.match(await compact.innerText(), /nonnegative terms let Tonelli recover the integral/);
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
