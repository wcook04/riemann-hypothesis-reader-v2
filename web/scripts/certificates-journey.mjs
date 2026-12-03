/** Replay the reader's numerical-evidence paths at wide and phone sizes. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { chromium } from "playwright";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || undefined });
const page = await browser.newPage({ viewport: { width: 1440, height: 960 } });
const errors = [];
page.on("pageerror", (error) => errors.push(error.message));
const screenshots = process.env.READER_SCREENSHOTS;
if (screenshots) await mkdir(screenshots, { recursive: true });

async function getJSON(url) {
  const response = await page.request.get(url);
  assert.equal(response.status(), 200, url);
  return response.json();
}
async function image(name) {
  if (screenshots) await page.screenshot({ path: path.join(screenshots, name + ".png") });
}
async function expansion(section, id, key) {
  await page.goto(base.href + "#/read/" + section + "?expansion=" + id);
  const disclosure = page.locator('.expansion details[data-calculation="' + key + '"]');
  await disclosure.locator("summary").click();
  await disclosure.getByText("Replay from the repository", { exact: true }).waitFor();
  return disclosure;
}

try {
  const catalog = await getJSON(new URL("data/certificates.json", base).href);
  const receipt = await getJSON(new URL(catalog.receipt, base).href);
  assert.equal(Object.keys(catalog.cards).length, 5);
  for (const card of Object.values(catalog.cards)) {
    if (card.evidence) {
      const response = await page.request.head(new URL(card.evidence, base).href);
      assert.equal(response.status(), 200, card.evidence);
    }
    assert.ok(card.source.endsWith(".py") && card.command.startsWith("python "));
  }
  const twists = await expansion("sec-density", "density-prime-9239-certificate", "twists");
  assert.ok((await twists.innerText()).includes(receipt.independent_rectangle_replay.boxes.toLocaleString("en-US")));
  assert.equal(new URL(await twists.getByText("Original verification record").getAttribute("href"), base).href,
    new URL("certificates/verification.json", base).href);
  assert.ok((await twists.getByText("Verification code").getAttribute("href")).endsWith(catalog.cards.twists.source));
  await twists.scrollIntoViewIfNeeded();
  await image("certificate-twists-wide");
  const remainder = await expansion("sec-sum", "sum-finite-remainder-certificate", "remainder");
  assert.ok((await remainder.innerText()).includes(receipt.deposited_input_replay.strict_remainder_bound));
  await page.goto(base.href + "#/read/sec-density?anchor=at-02-n057&record=02-n057");
  await page.locator('.evidence-panel').getByText('Extra details', { exact: true }).click();
  await page.locator('.evidence-panel details[data-calculation="twists"] summary').first().click();
  await page.locator('.evidence-panel details[data-calculation="twists"][open]').first().waitFor();
  await page.keyboard.press("3");
  const source = page.getByRole("tabpanel", {name:"sources for the passage"});
  const sourceCard = source.locator('[data-record="02-n057"] details[data-calculation="twists"]');
  await sourceCard.locator("summary").click();
  assert.ok((await sourceCard.innerText()).includes(receipt.independent_rectangle_replay.boxes.toLocaleString("en-US")));
  assert.ok((await sourceCard.getByText("Verification code").getAttribute("href")).endsWith(catalog.cards.twists.source));
  await page.setViewportSize({ width: 375, height: 812 });
  const theta = await expansion("sec-cm", "cm-theta-valuations", "theta");
  assert.ok((await theta.innerText()).includes(receipt.exact_examples.theta_undetermined.toLocaleString("en-US")));
  const cofactor = await expansion("sec-examples", "r7-06-a1", "cofactor");
  assert.ok((await cofactor.innerText()).includes("factorisation is open"));
  assert.ok((await cofactor.innerText()).includes(receipt.exact_examples.lemniscate_cofactor_digits.toLocaleString("en-US")));
  await cofactor.scrollIntoViewIfNeeded();
  await image("certificate-cofactor-phone");
  assert.ok(await cofactor.evaluate(el => el.scrollWidth <= el.clientWidth + 1), "Certificate overflows its mobile panel");
  const density = await expansion("sec-density", "density-explicit-bound", "density");
  assert.ok((await density.innerText()).includes(receipt.density_comparison.printed_bound_ratio_at_204_less_than));
  await page.goto(base.href + "#/read/sec-list?expansion=intro-analytic");
  await page.locator(".expansion").waitFor();
  assert.equal(await page.locator(".expansion [data-calculation]").count(), 0);
  assert.deepEqual(errors, []);
  console.log("All five numerical checks, local receipts, source links and mobile layouts passed.");
} finally {
  await browser.close();
}
