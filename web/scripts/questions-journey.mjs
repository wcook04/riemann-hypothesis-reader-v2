/** Exercise both question editions and their exact passage links on a served release. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { chromium } from "playwright";

const base = new URL(process.argv[2] || "http://127.0.0.1:8000/");
const screenshots = process.env.READER_SCREENSHOTS;
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});
const outline = "#questions/outline%3Alem%3Alandau%2Fsign-is-needed";
const short = "#questions/short%3A01-n002%2F1";
const title = "What does nonnegativity force at the convergence boundary?";

function answerSource(copy) {
  return copy.evaluate((node) => {
    const authored = node.cloneNode(true);
    authored.querySelectorAll(".rh-equation-expand").forEach((button) => button.remove());
    for (const math of authored.querySelectorAll("math")) {
      const tex = math.querySelector('annotation[encoding="application/x-tex"]');
      math.replaceWith(tex?.textContent ?? math.textContent ?? "");
    }
    return authored.textContent.replace(/\s+/g, " ").trim();
  });
}

try {
  for (const width of [1280, 390]) {
    const page = await browser.newPage({
      viewport: { width, height: width === 390 ? 844 : 900 },
    });
    page.setDefaultTimeout(8000);
    const errors = [];
    const requests = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => requests.push(r.url()));
    await page.goto(new URL("#questions?section=sec-landau", base).href);
    const first = page.locator('.q-index a[href*="sign-is-needed"]');
    await first.focus();
    await page.keyboard.press("Enter");
    await page.waitForURL((u) => u.hash === outline + "?section=sec-landau");
    await page.getByRole("heading", { name: title }).waitFor();
    await page.locator(".q-answer .q-copy math").first().waitFor();
    assert.ok(
      requests.every((url) => !url.endsWith("question-search.json")),
      "answer text index is lazy",
    );
    assert.equal(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      true,
    );
    if (screenshots) {
      await mkdir(screenshots, { recursive: true });
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({
        path: path.join(screenshots, "questions-" + width + ".png"),
        animations: "disabled",
      });
    }
    const sources = page.locator(".q-sources summary");
    await sources.focus();
    await page.keyboard.press("Enter");
    assert.ok((await page.locator(".q-sources[open] li").count()) > 0);
    await page.locator(".q-passage").click();
    await page
      .locator('details[data-question="sign-is-needed"][open]')
      .waitFor();
    await page.goBack();
    await page.getByRole("heading", { name: title }).waitFor();

    await page.goto(new URL(short, base).href);
    await page.locator('.q-copy math[data-math-renderer="katex"]').first().waitFor();
    const shortAnswer = await answerSource(page.locator(".q-copy"));
    await page.locator(".q-passage").click();
    await page.waitForURL((u) => u.hash.includes("record=01-n002"));
    await page
      .locator('.record[data-record="01-n002"]:visible')
      .first()
      .waitFor();
    await page.getByRole("tab", { name: "Context", exact: true }).click();
    const context = page.getByRole("tabpanel", { name: "context for the passage" });
    const mark = context.locator('[data-record="01-n002"]');
    const related = mark.getByRole("region", { name: "Questions about this passage" });
    const question = related.locator("details").first();
    const passageUrl = page.url();
    const paperTop = await page.locator("#paper").evaluate((paper) => paper.scrollTop);
    const summary = question.locator("summary");
    await summary.focus();
    await summary.press("Enter");
    const inlineAnswer = question.locator(".q-copy");
    await inlineAnswer.locator('math[data-math-renderer="katex"]').first().waitFor();
    assert.equal(await answerSource(inlineAnswer), shortAnswer);
    assert.equal(page.url(), passageUrl, "Opening an answer keeps the same passage URL");
    if (width > 500)
      assert.equal(await page.locator("#paper").evaluate((paper) => paper.scrollTop), paperTop);
    await summary.press("Enter");
    await inlineAnswer.waitFor({ state: "hidden" });
    assert.equal(await related.getByRole("link", { name: /^Browse/ }).count(), 0);
    await page.goto(new URL("#questions?record=01-n002", base).href);
    await page.locator(".q-index a").first().waitFor();
    assert.equal(await page.locator("dialog.dock-sheet[open]").count(), 0, "leaving the companion releases the phone's modal focus");

    const centring = "#/read/sec-sum?anchor=at-02-n013&record=02-n013";
    await page.goto(new URL(centring, base).href);
    const companion = page.locator('.passage-dock[data-record="02-n013"]:visible').first();
    const questions = companion.getByRole("region", { name: "Questions about this passage" });
    const code = companion.locator(".inline-lean__source");
    const graph = companion.locator(".dock-graph .lg");
    await code.getByText("re_logDerivMean_one_eq_add_re_logDeriv", { exact: true }).waitFor();
    await companion.locator(".inline-lean__summary").getByText(/For a prime/).waitFor();
    await graph.waitFor();
    const questionPrompt = questions.locator("summary", { hasText: /Why must the centring constant/ });
    await questionPrompt.waitFor();
    assert.equal(await questions.locator("summary").count(), 5);
    assert.equal(
      await companion.getByText(/Point at or focus a card|About this declaration|At these words|Full-edition TeX/).filter({ visible: true }).count(),
      0,
    );
    assert.ok(
      await questions.evaluate(region => region.previousElementSibling?.matches(".dock-graph")),
      "Questions directly follow the graph"
    );
    await questionPrompt.click();
    await questions.locator("details[open] .q-copy").getByText(/constant/i).first().waitFor();
    assert.equal(new URL(page.url()).hash, centring);
    await questionPrompt.click();
    await companion.getByText("Extra details", { exact: true }).click();
    await companion.getByRole("link", { name: /Full-edition TeX/ }).waitFor();
    await companion.getByRole("link", { name: "Open Lean source" }).click();
    const inspector = page.getByRole("dialog", { name: "Annotated Lean" });
    await inspector.locator('[data-lean-line="151"]').waitFor();
    await inspector.locator(".lean-view__line-ties summary").first().click();
    const tie = inspector.getByRole("link", { name: "In the paper", exact: true });
    await tie.first().waitFor();
    assert.equal(await inspector.getByText(/\\begin\{equation\}/).filter({visible: true}).count(), 0);
    await page.keyboard.press("Escape");
    await page.waitForURL((u) => u.hash === centring);

    await page.goto(new URL("#questions", base).href);
    const [answerIndex] = await Promise.all([
      page.waitForResponse((response) => response.url().endsWith("question-search.json")),
      page.getByRole("searchbox", { name: "Search questions and answers" }).fill("signed density"),
    ]);
    assert.ok(answerIndex.ok());
    await page.waitForFunction(() => !document.querySelector(".q-count")?.textContent.includes("Searching answers"));
    await first.waitFor();
    assert.ok(requests.some((url) => url.endsWith("question-search.json")));
    await page
      .getByRole("button", { name: "Short edition", exact: true })
      .click();
    assert.equal(await first.count(), 0);
    await page.goto(new URL("#questions?record=unknown", base).href);
    await page.getByText("0 questions", { exact: true }).waitFor();

    await page.goto(new URL("#/read/sec-box", base).href);
    await page.getByRole("button", { name: "Search the reader" }).click();
    const search = page.getByRole("combobox");
    await search.fill(title);
    await page.getByRole("option").first().filter({ hasText: title }).waitFor();
    await search.press("Enter");
    await page.waitForURL((u) => u.hash === outline);
    await page.getByRole("heading", { name: title }).waitFor();

    await page.goto(new URL("#/read/sec-box", base).href);
    await page.getByRole("button", { name: "Search the reader" }).click();
    await search.fill("New.Data.exists_hasSum_inner_singleLift");
    await page.getByRole("button", { name: "Lean", exact: true }).click();
    await page
      .getByRole("option")
      .first()
      .filter({ hasText: "New.Data.exists_hasSum_inner_singleLift" })
      .click();
    await page.waitForURL((u) =>
      u.hash.startsWith(
        "#/read/sec-box?lean=New.Data.exists_hasSum_inner_singleLift&leanLine=",
      ),
    );
    await page
      .getByRole("region", { name: "Annotated source lines" })
      .waitFor();
    assert.deepEqual(errors, []);
    await page.close();
    console.log("Question and source journeys passed at " + width + " px.");
  }
} finally {
  await browser.close();
}
