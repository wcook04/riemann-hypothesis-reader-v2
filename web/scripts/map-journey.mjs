/** Exercise all three public maps on the built project URL. */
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
  viewport: { width: 1440, height: 960 },
  colorScheme: "light",
});
const errors = [];
page.on("pageerror", (error) => errors.push(error.message));
async function shot(name) {
  if (output) await page.screenshot({ path: path.join(output, name + ".png") });
}
try {
  await page.goto(base.href);
  const overview = page.getByRole("region", {
    name: "Proof overview",
    exact: true,
  });
  await overview.locator("[data-proof-node]").first().waitFor();
  assert.equal(await overview.locator("[data-proof-node]").count(), 14);
  await overview
    .locator("svg path.m-wire")
    .first()
    .waitFor({ state: "attached" });
  await overview.getByRole("button", { name: "Enlarge proof map" }).click();
  await overview.getByRole("button", { name: "Fit", exact: true }).click();
  const criterion = overview.locator(
    '[data-proof-node="thm:criterion"][data-tone]',
  );
  await criterion.waitFor();
  const palette = await (
    await page.request.get(new URL("data/topics.json", base).href)
  ).json();
  const stored = palette.topics.find(
    (t) => t.id === palette.by.argument["thm:criterion"][0],
  );
  const cssTone = () =>
    criterion.evaluate((n) =>
      getComputedStyle(n).getPropertyValue("--tone").trim(),
    );
  assert.equal(await cssTone(), stored.light);
  await page.emulateMedia({ colorScheme: "dark" });
  assert.equal(await cssTone(), stored.dark);
  await shot("opening-dark");
  await page.emulateMedia({ colorScheme: "light" });
  await shot("opening-proof-map");
  await overview.locator('[data-proof-node="thm:criterion"]').click();
  await page.locator(".m-selected h2").waitFor();
  for (const [name, tab, source, start] of [
    ["argument", "Argument", "argument-graph", "thm:criterion"],
    ["proof", "Proof map", "proof-map", "thm:criterion"],
    ["evidence", "Evidence", "evidence-graph", "anchor:thm:criterion"],
  ]) {
    await page
      .getByRole("navigation", { name: "Proof maps" })
      .getByRole("link", { name: tab, exact: true })
      .click();
    const data = await (
      await page.request.get(
        new URL("data/record/" + source + ".json", base).href,
      )
    ).json();
    const nodes = new Set([
      ...(data.nodes || []).map((n) => n.id),
      ...data.edges.flatMap((e) => [e.from, e.to]),
    ]);
    const links = data.edges.filter((e) => e.from === start || e.to === start);
    await page.waitForFunction(
      (n) => document.querySelectorAll(".m-edge").length === n,
      links.length,
    );
    await page.waitForFunction(
      (n) => document.querySelectorAll(".m-index ul a").length === n,
      nodes.size,
    );
    await page.locator(".m-edge summary").first().click();
    await page.locator(".m-edge[open] .m-open").waitFor();
    await page
      .locator(".m-wires .m-wire")
      .first()
      .waitFor({ state: "attached" });
    await shot(name + "-focus");
    await page.getByRole("button", { name: "Whole map", exact: true }).click();
    const plot = page.locator(".m-whole");
    await plot.locator("svg a").first().waitFor({ state: "attached" });
    assert.equal(await plot.locator("svg a").count(), nodes.size);
    await plot.getByLabel("All connections").check();
    assert.equal(await plot.locator("line").count(), data.edges.length);
    const next = plot.locator("svg a").nth(1),
      hash = await next.getAttribute("href");
    await next.click();
    await page.waitForURL((url) => url.hash === hash);
    await page.goBack();
    await page.locator(".m-node.m-focus").waitFor();
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(base.href + "#map/evidence/anchor%3Athm%3Acriterion");
  await page.locator(".m-selected h2").waitFor();
  await page.getByRole("button", { name: /Find a node/ }).click();
  await page.getByRole("searchbox", { name: "Find a node" }).fill("Landau");
  const hit = page.locator(".m-index ul a").first();
  await hit.click();
  await page.locator(".m-index:not(.m-index-show)").waitFor();
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth + 1,
    ),
  );
  await shot("map-mobile");
  assert.deepEqual(errors, []);
  console.log(
    "Whole proof preview, all three graphs, every plotted node and edge, search, mobile, source connections and history passed.",
  );
} finally {
  await browser.close();
}
