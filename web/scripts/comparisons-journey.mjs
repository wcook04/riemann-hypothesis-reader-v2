/** Verify exact short/expansion anchors, including distinct original results at one anchor. */
import assert from "node:assert/strict";
import { chromium } from "playwright";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || undefined });
const page = await browser.newPage({ viewport: { width: 1440, height: 960 } });
const errors = [];
page.on("pageerror", (error) => errors.push(error.message));
const cases = [
  ["original-029", "Theorem 4.1"],
  ["original-031", "Equation 4.2"],
  ["original-032", "Equation 4.3"],
  ["original-033", "Equation 4.4"],
];

async function visit(section, fields) {
  await page.goto(new URL("#/read/" + section + "?" + new URLSearchParams(fields), base).href);
}
async function openComparison(disclosure) {
  const summary = disclosure.locator("summary");
  await summary.waitFor();
  if (!(await disclosure.evaluate((el) => el.open))) await summary.click();
  return disclosure.getByRole("link");
}
try {
  const archive = await (await page.request.get(new URL("data/record/result-comparisons.json", base).href)).json();
  const records = new Map(archive.results.map((row) => [row.result_id, row]));
  const catalog = await (await page.request.get(new URL("data/comparison-links.json", base).href)).json();
  for (const [label, entry] of Object.entries(catalog)) {
    assert.equal(new Set(entry.results.map((row) => row.id)).size, entry.results.length);
    for (const row of entry.results) {
      assert.equal(records.get(row.id).anchor_id, label);
      assert.equal(row.page, records.get(row.id).original_pdf_page);
    }
  }
  assert(!catalog["eq:M"] && !catalog["eq:Rp"], "uncovered and merged labels stay out");

  const passage = { anchor: "at-02-n048", record: "02-n048" };
  const rail = page.getByRole("region", { name: "Passage evidence" });
  for (const [id, title] of cases) {
    await visit("sec-density", passage);
    await rail.locator('[data-record="02-n048"]').waitFor();
    if (id === cases[0][0]) {
      await rail.getByText("Sources and comparisons", { exact: true }).click();
      assert.deepEqual(await (await openComparison(rail.locator(".comparison-links"))).allTextContents(), cases.map(([, name]) => name));
    }
    await page.keyboard.press("4");
    const compare = page.getByRole("tabpanel", {name:"compare for the passage"});
    const disclosure = compare.locator('[data-record="02-n048"] .comparison-links');
    const links = await openComparison(disclosure);
    assert.deepEqual(await links.allTextContents(), cases.map(([, name]) => name));
    const link = disclosure.getByRole("link", { name: title, exact: true });
    assert.equal(await link.getAttribute("href"), "#archive/comparisons/" + id);
    await link.click();
    const detail = page.locator(".archive-detail");
    await detail.getByRole("heading", { level: 2 }).waitFor();
    assert((await detail.locator("h2").innerText()).startsWith(title));
    await detail.getByText("Passages compared", { exact: true }).click();
    assert.deepEqual(await detail.locator("pre").allTextContents(), [
      records.get(id).original_quote, records.get(id).adapted_quote,
    ]);
  }

  await visit("sec-density", { label: "thm:choice" });
  const paper = page.locator('[data-document="sec-density"]');
  const local = paper.locator(".comparison-links");
  assert.deepEqual(await (await openComparison(local)).allTextContents(), cases.map(([, title]) => title));
  assert(await local.evaluate((el) => el.parentElement.previousElementSibling?.id === "thm:choice"));

  await page.setViewportSize({ width: 390, height: 844 });
  await visit("sec-det", { expansion: "det-conjugation", owner: "det-conjugation", label: "eq:fischer" });
  const expanded = page.locator('[data-document="det-conjugation"] .comparison-links');
  assert.equal(await (await openComparison(expanded)).first().getAttribute("href"), "#archive/comparisons/original-100");
  assert.equal(await page.locator("#paper .comparison-links").count(), 1);

  await visit("sec-density", { anchor: "at-02-t047", record: "02-t047", label: "thm:choice" });
  await rail.locator('[data-record="02-t047"]').waitFor();
  assert.equal(await rail.locator(".comparison-links").count(), 0, "unlabeled selected phrase wins over a stale route label");
  await page.getByRole("tab", {name:"Compare",exact:true}).click();
  const selected = page.getByRole("tabpanel", {name:"compare for the passage"}).locator('[data-record="02-t047"]');
  await selected.waitFor();
  assert.equal(await selected.locator(".comparison-links").count(), 0, "the comparison tab also respects the selected phrase");
  await visit("sec-list", { label: "thm:intro-grh" });
  await page.locator('[id="loc-thm:intro-grh"]').waitFor({ state: "attached" });
  assert.equal(await page.locator('[data-document="sec-list"] .comparison-links').count(), 0);
  assert.deepEqual(errors, []);
  console.log("Passed comparison journeys for four distinct original results, a nested expansion, and unlinked passages.");
} finally {
  await browser.close();
}
