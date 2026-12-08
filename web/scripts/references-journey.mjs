/** The same two source references across a two-page desk and a phone. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { chromium } from "playwright";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const shots = process.env.READER_SCREENSHOTS;
if (shots) await mkdir(shots, { recursive: true });
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});

async function place(page, reference) {
  // End the initial heading landing before synthetic scrollIntoView, just
  // as the reader's first key or pointer input would.
  await reference.focus();
  await page.keyboard.press("Shift");
  return reference.evaluate((link) => {
    link.scrollIntoView({ block: "center" });
    return link.getBoundingClientRect().top;
  });
}

async function run(width, height) {
  const context = await browser.newContext({
    viewport: { width, height },
    colorScheme: "light",
  });
  const page = await context.newPage();
  const failures = [];
  page.on("pageerror", (error) => failures.push(error.message));
  const source = (id, label) =>
    page.locator(`[data-document="${id}"] a[data-label="${label}"]`).first();
  const card = page.locator(".ref-inset");
  const openSection = async (part) => {
    await page.goto(new URL(`#/read/${part}`, base).href);
    await page.locator(`[data-document="${part}"]`).waitFor();
    await page
      .locator('#paper [data-document="begin"]')
      .waitFor({ state: "attached" });
    await page.evaluate(() => document.fonts.ready);
  };
  const shot = async (name) => {
    if (shots)
      await page.screenshot({
        path: path.join(shots, `reference-${width}-${name}.png`),
      });
  };
  try {
    await openSection("sec-landau");
    const theorem = source("sec-landau", "thm:criterion");
    const before = await place(page, theorem);
    const address = page.url();
    const destination = await theorem.getAttribute("href");
    await theorem.press("Enter");
    await card.waitFor();
    assert.equal(page.url(), address);
    assert.equal(await card.getAttribute("aria-label"), "Theorem 3.2");
    assert.equal(
      await card.locator("p > strong").first().innerText(),
      "Theorem 3.2",
    );
    const exact = (node) =>
      Array.from(node.querySelectorAll("annotation")).map((a) => a.textContent);
    assert.deepEqual(
      await card.evaluate(exact),
      await page
        .locator('[data-document="sec-box"] [id="thm:criterion"]')
        .evaluate(exact),
    );
    assert.equal(
      await card
        .locator(".ref-inset__go")
        .evaluate((a) => a === document.activeElement),
      true,
    );
    assert.equal(
      await card
        .locator(
          "[id],[data-anchor],[data-topic-start],[data-topic-anchor],[data-source-labels]",
        )
        .count(),
      0,
    );
    assert.ok(
      Math.abs(
        (await theorem.evaluate((a) => a.getBoundingClientRect().top)) - before,
      ) <= 2,
      "opening moves the referring line",
    );
    await shot("theorem");
    await page.keyboard.press("Escape");
    await card.waitFor({ state: "detached" });
    assert.equal(
      await theorem.evaluate((a) => a === document.activeElement),
      true,
    );
    await page.goForward();
    await card.waitFor();
    await page.goBack();
    await card.waitFor({ state: "detached" });

    // Modified links and a fresh tab still resolve to the numbered original.
    const popup = context.waitForEvent("page");
    await theorem.click({
      modifiers: [process.platform === "darwin" ? "Meta" : "Control"],
    });
    const tab = await popup;
    await tab.waitForURL((url) => url.hash === destination);
    await tab
      .locator('[data-document="sec-box"] [id="loc-thm:criterion"]')
      .waitFor({ state: "attached" });
    assert.equal(await card.count(), 0);
    await tab.close();

    await openSection("sec-seesaw");
    const equation = source("sec-seesaw", "eq:sfin");
    await place(page, equation);
    await equation.click();
    await card.waitFor();
    const original = page
      .locator('[data-document="sec-abc"] .rh-math[data-source-labels~="eq:sfin"]')
      .first();
    assert.deepEqual(await card.evaluate(exact), [
      await original.locator("annotation").textContent(),
    ]);
    assert.deepEqual(await card.locator(".equation-number").allTextContents(), [
      "(9.1)",
      "(9.2)",
    ]);
    assert.equal(
      await card
        .locator(
          "[id],[data-anchor],[data-topic-start],[data-topic-anchor],[data-source-labels]",
        )
        .count(),
      0,
    );
    const noOverflow = await card.evaluate(
      (box) =>
        box.scrollWidth <= box.clientWidth + 1 &&
        document.documentElement.scrollWidth <= innerWidth + 1,
    );
    assert.ok(noOverflow, "reference overflows its reading column");
    await card.scrollIntoViewIfNeeded();
    await shot("equation");
    await card.getByRole("link", { name: "Go to Equation (9.1)" }).click();
    await page.waitForURL((url) => url.hash.includes("label=eq%3Asfin"));
    await card.waitFor({ state: "detached" });
    assert.equal(await page.locator('[id="loc-eq:sfin"]').count(), 1);
    await page.goBack();
    await card.waitFor();
    await card.getByRole("button", { name: "Close", exact: true }).click();
    await card.waitFor({ state: "detached" });
    const section = source("sec-seesaw", "sec:abc");
    await section.click();
    await page.waitForURL((url) => url.hash.includes("label=sec%3Aabc"));
    assert.equal(await card.count(), 0);
    // The reader can scroll away after arriving at a deep link, then encounter
    // that very label again. Its jump has to work at an unchanged address.
    await page.goto(new URL("#/read/sec-sum?label=eq%3Acd", base).href);
    const same = source("sec-sum", "eq:cd");
    await place(page, same);
    await same.click();
    await card.waitFor();
    await card.getByRole("link", { name: "Go to Equation (2.4)" }).click();
    await card.waitFor({ state: "detached" });
    assert.equal(
      await page.evaluate(() => document.activeElement.id),
      "loc-eq:cd",
    );
    await page.goBack();
    await card.waitFor();
    await page.goForward();
    await card.waitFor({ state: "detached" });
    assert.equal(
      await page.evaluate(() => document.activeElement.id),
      "loc-eq:cd",
    );

    const pdf = page.getByRole("link", { name: "PDF", exact: true });
    const text = page.getByRole("link", { name: "Text", exact: true });
    const documentLink = page.locator(".pdf-sheet > a");
    const pdfViewer = page.locator(".pdf-sheet object");
    async function checkPdf(filename, physicalPage) {
      await pdf.click();
      await documentLink.waitFor();
      const address = `paper/${filename}.pdf#page=${physicalPage}`;
      assert.equal(await documentLink.getAttribute("href"), address);
      assert.equal(await pdfViewer.getAttribute("data"), address);
    }
    await checkPdf("Rubinstein-short", 3);
    await text.click();
    await page.locator('[id="loc-eq:cd"]').waitFor({ state: "attached" });

    const expansion = "box-explicit-zero-expansion";
    const label = "prop:fixed-power-criterion";
    const expansionHash =
      "#/read/sec-box?" + new URLSearchParams({ expansion, owner: expansion, label });
    const proposition = page.locator('[id="loc-' + label + '"]');
    await page.goto(new URL(expansionHash, base).href);
    await proposition.waitFor({ state: "attached" });
    await checkPdf("Rubinstein-expansions", 26);
    await page.reload();
    await documentLink.waitFor();
    assert.equal(await documentLink.getAttribute("href"), "paper/Rubinstein-expansions.pdf#page=26");
    await text.click();
    await page.waitForURL((url) => url.hash === expansionHash);
    await proposition.waitFor({ state: "attached" });
    await page.waitForFunction((id) => document.activeElement?.id === id, "loc-" + label);

    // Older PDF links carried the expansion owner without the expansion field.
    const legacy = "#/read/sec-box?" + new URLSearchParams({ owner: expansion, label, format: "pdf" });
    await page.goto(new URL(legacy, base).href);
    await documentLink.waitFor();
    assert.equal(await documentLink.getAttribute("href"), "paper/Rubinstein-expansions.pdf#page=26");
    await text.click();
    await proposition.waitFor({ state: "attached" });
    assert.deepEqual(failures, []);
    console.log(
      `${width}px: reference previews, exact jumps, history, keyboard and PDF round trip passed`,
    );
  } finally {
    await context.close();
  }
}

async function latePredecessor(width) {
  const page = await browser.newPage({
    viewport: { width, height: width > 600 ? 900 : 844 },
    colorScheme: "light",
  });
  let release;
  const earlier = new Promise((resolve) => {
    release = resolve;
  });
  await page.route("**/data/section/sec-list.json", async (request) => {
    await earlier;
    await request.continue();
  });
  try {
    await page.goto(new URL("#/read/sec-landau", base).href);
    const source = page
      .locator('[data-document="sec-landau"] a[data-label="thm:criterion"]')
      .first();
    await source.waitFor({ state: "attached" });
    await page
      .locator('#paper [data-document="front"]')
      .waitFor({ state: "attached" });
    await page
      .locator('#paper [data-document="begin"]')
      .waitFor({ state: "attached" });
    await page.evaluate(() => document.fonts.ready);
    await place(page, source);
    await page.keyboard.press("Enter");
    await page.locator(".ref-inset").waitFor();
    const predecessor = page.locator('#paper [data-document="sec-list"]');
    assert.equal(await predecessor.count(), 0);
    const before = await source.evaluate((link) => link.getBoundingClientRect().top);
    const address = page.url();
    release();
    await predecessor.waitFor({ state: "attached" });
    await page.waitForFunction(
      () => !document.getElementById("paper").style.overflowAnchor,
    );
    await page.evaluate(() => document.fonts.ready);
    const after = await source.evaluate((link) => link.getBoundingClientRect().top);
    assert.ok(
      Math.abs(after - before) <= 2,
      `late predecessor moved the referring line from ${before} to ${after}`,
    );
    assert.equal(page.url(), address);
    assert.equal(
      await page
        .locator(".ref-inset__go")
        .evaluate((link) => link === document.activeElement),
      true,
    );
    console.log(
      `${width}px: reference line and focus held as the earlier section arrived`,
    );
  } finally {
    release();
    await page.close();
  }
}
try {
  await run(1920, 1080);
  await run(390, 844);
  await latePredecessor(1440);
  await latePredecessor(390);
  // Missing target bodies fall back to their original address. This fixture
  // changes only the fetched statement's source id, retaining the index and link.
  const missing = await browser.newContext();
  const fallback = await missing.newPage();
  try {
    await fallback.route("**/data/section/sec-box.json", async (route) => {
      const response = await route.fetch();
      const body = await response.json();
      assert.ok(body.html.includes('id="thm:criterion"'));
      body.html = body.html.replace(
        'id="thm:criterion"',
        'id="unavailable-statement"',
      );
      await route.fulfill({ response, json: body });
    });
    await fallback.goto(new URL("#/read/sec-landau", base).href);
    await fallback
      .locator('[data-document="sec-landau"] a[data-label="thm:criterion"]')
      .first()
      .click();
    await fallback.waitForURL((url) =>
      url.hash.includes("label=thm%3Acriterion"),
    );
    assert.equal(await fallback.locator(".ref-inset").count(), 0);
    console.log("Missing target body followed the original link.");
  } finally {
    await missing.close();
  }
} finally {
  await browser.close();
}
