/** Exercise the Navier title flight through a real click on an RH manuscript mark. */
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
const first = 'button[data-anchor="at-01-t001"]';
const second = 'button[data-anchor="at-01-n021"]';

async function setup(reducedMotion = "no-preference", pause = false) {
  const page = await browser.newPage({
    viewport: { width: 1380, height: 900 },
    reducedMotion,
  });
  await page.addInitScript(
    ({ pause }) => {
      window.flights = [];
      new MutationObserver((records) => {
        for (const record of records)
          for (const node of record.addedNodes) {
            if (
              !(
                node instanceof HTMLElement && node.matches(".selection-flight")
              )
            )
              continue;
            const animation = node.getAnimations()[0];
            const flight = {
              frames: [],
              framesSeen: 0,
              text: node.textContent,
            };
            window.flights.push(flight);
            if (pause) {
              animation.pause();
              animation.currentTime = 0;
            }
            function frame() {
              if (!node.isConnected) return;
              const { x, y } = node.getBoundingClientRect();
              flight.frames.push([x, y]);
              flight.framesSeen++;
              if (pause && flight.framesSeen === 1) {
                animation.currentTime =
                  animation.effect.getTiming().duration / 2;
              } else if (pause && flight.framesSeen === 2) {
                flight.paused = true;
              }
              requestAnimationFrame(frame);
            }
            requestAnimationFrame(frame);
          }
      }).observe(document, { childList: true, subtree: true });
    },
    { pause },
  );
  await page.goto(base.href);
  const index = await page.request.get(new URL("data/reader.json", base).href);
  assert.ok(index.ok());
  const { sections } = await index.json();
  // Exercise hover on the stable manuscript. Startup is tested independently.
  await page.waitForFunction(
    (count) => document.querySelectorAll("#paper [data-document]").length >= count,
    sections.length,
  );
  await page
    .locator('#paper [data-topic-anchor="at-01-t001"]')
    .first()
    .waitFor({ state: "attached" });
  await page.evaluate(() => document.fonts.ready);
  // Pointer input stops the reader's automatic initial landing. Let the real
  // paper scroll finish before starting the hover dwell.
  const paper = await page.locator("#paper").boundingBox();
  await page.mouse.click(paper.x + 3, paper.y + 150);
  await page.locator(first).evaluate((mark) =>
    mark.scrollIntoView({ block: "center", behavior: "instant" }),
  );
  await page.evaluate(async () => {
    await new Promise(requestAnimationFrame);
    await new Promise(requestAnimationFrame);
    await new Promise(requestAnimationFrame);
  });
  return page;
}
try {
  const page = await setup("no-preference", Boolean(shots));
  await page.locator(first).hover();
  const visibleRecord = page
    .getByRole("tabpanel")
    .locator('[data-record="01-t001"]');
  await visibleRecord
    .getByRole("region", { name: "Passage annotation" })
    .first()
    .waitFor();
  assert.ok(
    !new URL(page.url()).hash.includes("anchor="),
    "hover previews the manuscript without pinning it",
  );
  assert.equal(
    await page.evaluate(() => window.flights.length),
    0,
    "hover is silent",
  );
  await page.locator(first).click();
  if (shots) {
    await page.waitForFunction(() => window.flights[0]?.paused);
    await page.screenshot({
      path: path.join(shots, "selection-flight-midpoint.png"),
    });
    await page
      .locator(".selection-flight")
      .evaluate((el) => el.getAnimations()[0].play());
  }
  await page.waitForFunction(
    () => window.flights.length && !document.querySelector(".selection-flight"),
  );
  const flight = await page.evaluate(() => window.flights[0]);
  assert.ok(flight.framesSeen >= 2);
  assert.ok(
    Math.hypot(...flight.frames.at(-1).map((x, i) => x - flight.frames[0][i])) >
      50,
  );
  const title = visibleRecord.locator(".dock-reading .record-line strong");
  assert.equal(await title.textContent(), "Dirichlet L-functions");
  assert.equal(flight.text, await title.textContent());
  await visibleRecord.getByRole("link", { name: "Open Lean source" }).waitFor();
  assert.equal(await visibleRecord.locator(".dock-reading .record-kind").count(), 0);
  assert.equal(await title.evaluate((el) => getComputedStyle(el).opacity), "1");
  if (shots)
    await page.screenshot({
      path: path.join(shots, "selection-flight-landed.png"),
    });
  await page.close();

  const rapid = await setup();
  // Warm the real record, then use keyboard activation for the second pick.
  // Waiting for a moving pointer target to stabilize can itself exceed 600ms.
  await rapid.locator(first).hover();
  await rapid.locator('[data-record="01-t001"]').first().waitFor();
  await rapid.evaluate(() => {
    window.activationTimes = [];
    document.addEventListener(
      "click",
      (event) => {
        if (event.target.closest?.("button[data-anchor]"))
          window.activationTimes.push(performance.now());
      },
      true,
    );
  });
  await rapid.locator(first).click();
  await rapid.waitForFunction(() => window.flights.length === 1);
  await rapid.locator(second).evaluate((el) => {
    el.scrollIntoView({ block: "center", behavior: "instant" });
    el.focus({ preventScroll: true });
  });
  await rapid.keyboard.press("Enter");
  await rapid.locator('[data-record="01-n021"]').first().waitFor();
  const times = await rapid.evaluate(() => window.activationTimes);
  assert.equal(times.length, 2);
  assert.ok(times[1] - times[0] < 600, "the selections must actually be rapid");
  assert.equal(
    await rapid.evaluate(() => window.flights.length),
    1,
    "rapid reselection lands immediately",
  );
  await rapid.close();

  const scrolling = await setup("no-preference", true);
  await scrolling.locator(first).hover();
  await scrolling.locator('[data-record="01-t001"]').first().waitFor();
  await scrolling.locator(first).click();
  await scrolling.waitForFunction(() => window.flights[0]?.paused);
  const offset = await scrolling.locator("#paper").evaluate((el) => el.scrollTop);
  await scrolling.mouse.wheel(0, 410);
  await scrolling.waitForFunction((start) => document.getElementById("paper").scrollTop > start + 50, offset);
  assert.equal(await scrolling.locator(".selection-flight").count(), 0);
  const heading = scrolling.locator('#desktop-companion [data-record="01-t001"] .dock-subject, #desktop-companion [data-record="01-t001"] .record-line strong').first();
  assert.equal(await heading.evaluate((el) => getComputedStyle(el).opacity), "1");
  await scrolling.close();

  for (const mode of ["reduce", "clipped"]) {
    const quiet = await setup(mode === "reduce" ? "reduce" : "no-preference");
    if (mode === "clipped")
      await quiet.addStyleTag({
        content:
          ".dock-reading :is(.record-line strong, .dock-subject) { transform: translateY(-200vh); }",
      });
    await quiet.locator(first).click();
    await quiet.locator('[data-record="01-t001"]').waitFor();
    assert.equal(await quiet.evaluate(() => window.flights.length), 0, mode);
    await quiet.close();
  }
  console.log(
    "Verified the paper-to-record flight, its landing, scroll interruption, hover, rapid reselection, reduced motion and clipped destination.",
  );
} finally {
  await browser.close();
}
