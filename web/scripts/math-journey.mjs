/** Replay difficult expressions in the published RH edition at real reading widths. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { chromium } from "playwright";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const output = process.env.READER_SCREENSHOTS;
if (output) await mkdir(output, { recursive: true });
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});
const page = await browser.newPage({
  viewport: { width: 1440, height: 900 },
  colorScheme: "light",
});
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
async function shot(name) {
  if (output) await page.screenshot({ path: path.join(output, name + ".png") });
}
async function open(section, label) {
  await page.goto(
    new URL(`#/read/${section}?label=${encodeURIComponent(label)}`, base).href,
  );
  const math = page
    .locator(
      `[data-document="${section}"] .rh-equation .rh-math[data-source-labels~="${label}"]`,
    )
    .first();
  await math.waitFor();
  await page.evaluate(() => document.fonts.ready);
  await math.evaluate((el) =>
    el.closest(".rh-equation").scrollIntoView({ block: "center" }),
  );
  return math;
}
async function remeasure(width, math) {
  await page.setViewportSize({ width, height: 900 });
  if (!math) return;
  const target = await math.elementHandle();
  try {
    await page.waitForFunction((el) => {
      const body = el.closest(".rh-equation-body");
      return body && body.scrollWidth <= body.clientWidth + 1;
    }, target, { timeout: 4000 });
  } catch (error) {
    throw new Error(`Equation at ${width}px did not settle: ${JSON.stringify(await read(math))}`, { cause: error });
  } finally {
    await target.dispose();
  }
}
async function read(math) {
  return await math.evaluate((m) => {
    const box = m.closest(".rh-equation"),
      body = box.querySelector(".rh-equation-body");
    const numbers = [...box.querySelectorAll(".equation-number")];
    return {
      width: box.clientWidth,
      formulaWidth: m.getBoundingClientRect().width,
      documentWidth: document.documentElement.scrollWidth,
      viewport: innerWidth,
      fit: box.dataset.fit,
      form: box.dataset.form,
      overflow: body.scrollWidth - body.clientWidth,
      size: parseFloat(getComputedStyle(m).fontSize),
      labels: m.dataset.sourceLabels,
      source: m.dataset.sourceTex,
      numbers: numbers.map((n) => n.textContent),
      numberY: numbers.map((n) => n.getBoundingClientRect().y),
      rows: m.querySelector("mtable")?.children.length || 0,
      topic: m.getAttribute("data-topic-anchor"),
      show: !box.querySelector("button.rh-equation-expand").hidden,
    };
  });
}
try {
  await page.goto(new URL("#/read/sec-sum?anchor=at-02-n012&record=02-n012", base).href);
  const lead = page.locator('.passage-dock[data-record="02-n012"]:visible [data-dock-layer="annotation"]');
  const paper = page.locator('[data-document="sec-sum"]');
  for (const scope of [paper, lead]) {
    await scope.locator('.rh-math[data-display="block"] .katex-html').first().waitFor();
    await scope.locator('.rh-math[data-display="inline"] .katex-html').first().waitFor();
    assert.equal(await scope.locator(".katex-html .tag").count(), 0, "KaTeX must not add equation numbers");
  }
  const printed = paper.locator('.rh-math[data-source-labels~="eq:Sdef"]').locator("..").locator("..");
  assert.deepEqual(await printed.locator(".equation-number").allTextContents(), ["(2.3)"]);

  // These two short display formulas had vertical scrollbars even though
  // their widths fitted the paper column.
  for (const [section, source] of [
    ["sec-cm", "kappa(-p^h"],
    ["sec-norm", "sum_\\alpha c_\\alpha"],
  ]) {
    await page.goto(new URL("#/read/" + section, base).href);
    const math = page
      .locator('[data-document="' + section + '"] .rh-equation-body > .rh-math')
      .filter({
        has: page
          .locator('annotation[encoding="application/x-tex"]')
          .filter({ hasText: source }),
      })
      .first();
    await math.waitFor({ state: "attached" });
    await page.evaluate(() => document.fonts.ready);
    const scroll = await math.evaluate((el) => {
      const body = el.parentElement;
      const { overflowX, overflowY } = getComputedStyle(body);
      body.scrollTop = 10;
      const vertical = body.scrollTop;
      body.scrollTop = 0;
      return [overflowX, overflowY, vertical, body.hasAttribute("tabindex")];
    });
    assert.deepEqual(scroll, ["visible", "visible", 0, false], section);
  }
  const index = await page.request.get(new URL("data/reader.json", base).href);
  const { sections } = await index.json();
  await page.waitForFunction(
    (count) =>
      document.querySelectorAll("#paper [data-document]").length >= count,
    sections.length,
  );
  const verticalDisplays = await page.locator("#paper .rh-equation-body").evaluateAll(
    (boxes) => boxes.filter((box) => getComputedStyle(box).overflowY === "auto").length,
  );
  assert.equal(verticalDisplays, 0, "No displayed equation can acquire a vertical scrollbar");
  const gram = await open("sec-det", "eq:Hsigma");
  await gram.locator('.katex-html[aria-hidden="true"]').waitFor();
  assert.equal(await gram.locator("math").count(), 1);
  const g = await read(gram);
  assert.equal(g.fit, "original");
  assert.match(g.source, /\\det\\operatorname\{Gram\}/);
  assert.deepEqual(g.numbers, ["(8.4)"]);
  assert.ok(g.overflow <= 1 && g.documentWidth <= g.viewport + 1);
  await shot("equation-gram-desktop");
  await remeasure(1920);
  const abc = await open("sec-abc", "eq:sfin"),
    original = await read(abc);
  assert.deepEqual(original.numbers, ["(9.1)", "(9.2)"]);
  assert.equal(original.rows, 2);
  assert.ok(["original", "scaled"].includes(original.fit));
  const savedTopic = original.topic;
  await remeasure(1440, abc);
  const desktop = await read(abc);
  assert.deepEqual(desktop.numbers, original.numbers);
  assert.ok(desktop.overflow <= 1 && desktop.documentWidth <= 1441, JSON.stringify(desktop));
  await remeasure(1024, abc);
  const narrow = await read(abc);
  assert.equal(narrow.fit, "reflowed");
  assert.equal(narrow.rows, 4);
  assert.deepEqual(narrow.numbers, original.numbers);
  assert.ok(narrow.numberY[0] < narrow.numberY[1]);
  assert.ok(
    narrow.size >= 15 && narrow.overflow <= 1 && narrow.documentWidth <= 1025,
  );
  await shot("equation-main-term-narrow");
  await remeasure(390, abc);
  const phone = await read(abc);
  assert.equal(phone.fit, "reflowed");
  assert.equal(phone.show, true);
  assert.deepEqual(phone.numbers, original.numbers);
  assert.ok(phone.overflow <= 1 && phone.documentWidth <= 391);
  assert.equal(phone.source, original.source);
  assert.equal(phone.topic, savedTopic);
  await shot("equation-main-term-phone");
  const box = abc.locator(
    "xpath=ancestor::span[contains(@class,'rh-equation') and not(contains(@class,'-body'))][1]",
  );
  const expand = box.getByRole("button", {
    name: "Expand equation (9.1), (9.2)",
  });
  await expand.focus();
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("dialog", { name: "Equations (9.1), (9.2)" });
  await dialog.waitFor();
  assert.equal(await dialog.locator("math").count(), 1);
  assert.equal(
    await dialog.locator(".formula-dialog__sheet").evaluate((el) => getComputedStyle(el).overflowY),
    "hidden",
  );
  const sheet = dialog.locator(".formula-dialog__sheet");
  const viewport = await sheet.elementHandle();
  await page.evaluate(() => document.fonts.ready);
  try {
    await page.waitForFunction((el) => el.scrollWidth <= el.clientWidth + 1, viewport, {
      timeout: 4000,
    });
  } catch (error) {
    const size = await sheet.evaluate((el) => ({
      width: el.clientWidth,
      scrollWidth: el.scrollWidth,
      formulaWidth: el.querySelector(".rh-math").getBoundingClientRect().width,
    }));
    throw new Error(`Expanded formula overflows at 390px: ${JSON.stringify(size)}`, { cause: error });
  } finally {
    await viewport.dispose();
  }
  await shot("equation-expanded-phone");
  await dialog.getByRole("button", { name: "As written" }).click();
  assert.equal(
    await dialog
      .locator("math mtable > mtr")
      .first()
      .locator("xpath=..")
      .locator(":scope > mtr")
      .count(),
    2,
  );
  await dialog.getByText("TeX source", { exact: true }).click();
  assert.equal(await dialog.locator("pre").textContent(), original.source);
  assert.ok(
    await dialog
      .locator(".formula-dialog__sheet")
      .evaluate((el) => el.scrollWidth > el.clientWidth),
  );
  assert.ok(
    await dialog.evaluate(
      (el) => el.getBoundingClientRect().right <= innerWidth,
    ),
  );
  await shot("equation-expanded-source-phone");
  await page.keyboard.press("Escape");
  await dialog.waitFor({ state: "detached" });
  assert.ok(await expand.evaluate((el) => el === document.activeElement));
  assert.equal(await page.locator('[id="loc-eq:sfin"]').count(), 1);
  await remeasure(1920);
  const restored = await read(abc);
  assert.equal(restored.fit, original.fit);
  assert.equal(restored.rows, 2);
  assert.deepEqual(restored.numbers, original.numbers);
  assert.deepEqual(errors, []);
  console.log(
    `KaTeX displays, Gram and two numbered main-term rows passed at 1920, 1440, 1024 and 390 px. Accessible MathML, source, topic links, number order, keyboard dialog and return focus verified.`,
  );
} finally {
  await browser.close();
}
