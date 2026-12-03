/** Exercise the numbered dock, actual scroll hosts and live demonstrations. */
import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { join } from "node:path";
import { chromium } from "playwright";

const base = process.argv[2] || "http://127.0.0.1:8000/";
const browser = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || undefined,
});
const captures = process.env.READER_SCREENSHOTS;
const paper = '[data-reader-scroll="paper"]';
const dock = '[data-reader-scroll="dock"]:visible';
const record =
  "#/read/sec-list?owner=sec-list&anchor=at-01-t001&record=01-t001";
const origin = new URL(record + "&pane=context", base).href;
if (captures) await mkdir(captures, { recursive: true });

async function searchDuringTour() {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const toolbar = page.getByRole("banner");
  const start = toolbar.getByRole("button", { name: "Show me around" });
  const search = toolbar.getByRole("button", { name: "Search the reader" });
  const field = page.getByRole("combobox", { name: "Search the paper, notes and maps" });
  const card = page.locator(".tour");
  const step = card.getByRole("img", { name: "Step 1 of 10" });
  const expansion = page.getByRole("region", {
    name: "Sampling at fifth powers using cancellation over primes",
  });
  try {
    await page.goto(origin);
    await page.locator('#desktop-companion [data-record="01-t001"]').waitFor();
    const offset = await page.locator(paper).evaluate((el) => {
      el.scrollTop = 340;
      return el.scrollTop;
    });
    const entries = await page.evaluate(() => history.length);
    await start.click();
    await step.waitFor();
    const tourAddress = page.url();
    await search.click();
    await field.fill("fifth powers");
    assert.equal(await card.isVisible(), false);
    await page.keyboard.press("Escape");
    await field.waitFor({ state: "detached" });
    await step.waitFor();
    assert.equal(page.url(), tourAddress);
    assert.ok(await search.evaluate((el) => el === document.activeElement));

    const next = card.getByRole("button", { name: "Next", exact: true });
    await next.focus();
    await page.keyboard.press("Control+k");
    await field.waitFor();
    await page.keyboard.press("Escape");
    await field.waitFor({ state: "detached" });
    await page.waitForFunction(() => document.activeElement?.matches(".tour__next"));

    await search.click();
    await field.fill("fifth powers");
    await page.getByRole("option", { name: /Sampling at fifth powers/ }).waitFor();
    await page.keyboard.press("Enter");
    await expansion.waitFor();
    await card.waitFor({ state: "detached" });
    const result = page.url();
    assert.equal(await page.evaluate(() => history.length), entries + 1);

    await page.goBack();
    await page.waitForURL(origin);
    await page.locator('#desktop-companion [data-record="01-t001"]').waitFor();
    await page.waitForFunction((top) =>
      Math.abs(document.getElementById("paper").scrollTop - top) < 2,
      offset,
    );
    await page.goForward();
    await page.waitForURL(result);
    await expansion.waitFor();
    assert.equal(await card.count(), 0);

    await page.goBack();
    await page.waitForURL(origin);
    await page.waitForFunction((top) =>
      Math.abs(document.getElementById("paper").scrollTop - top) < 2,
      offset,
    );
    await start.click();
    await step.waitFor();
    await search.click();
    await page.getByRole("group", { name: "Search within" })
      .getByRole("button", { name: "Maps", exact: true }).click();
    await field.fill("Landau");
    await page.getByRole("option", { name: /Argument map.*Landau’s upper bound/ }).click();
    await page.getByRole("button", { name: /Back to paper/ }).click();
    await page.waitForURL((url) => {
      const canonical = (hash) => {
        const [path, query] = hash.split("?");
        const params = new URLSearchParams(query);
        params.sort();
        return path + "?" + params;
      };
      return canonical(url.hash) === canonical(new URL(origin).hash);
    });
    await page.waitForFunction((top) =>
      Math.abs(document.getElementById("paper").scrollTop - top) < 2,
      offset,
    );
    assert.equal(await card.count(), 0);
    console.log("1920×1080: search owns Escape, and browser history and Back to paper restore the tour's origin.");
  } finally {
    await page.close();
  }
}
try {
  await searchDuringTour();
  for (const width of [1440, 390]) {
    const page = await browser.newPage({
      viewport: { width, height: width < 500 ? 844 : 920 },
      reducedMotion: width < 500 ? "reduce" : "no-preference",
    });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.setDefaultTimeout(10000);
    const card = page.locator(".tour");
    async function landed(n) {
      await page
        .locator(
          '.tour[data-tour-step="' + n + '"]:not([data-waiting]) .tour__yours',
        )
        .waitFor();
      assert.equal(
        await card.getByRole("img").getAttribute("aria-label"),
        "Step " + n + " of 10",
      );
      await page.waitForFunction(() => {
        const b = document.querySelector(".tour")?.getBoundingClientRect();
        return (
          b &&
          b.left >= 0 &&
          b.right <= innerWidth + 1 &&
          b.top >= 0 &&
          b.bottom <= innerHeight + 1
        );
      });
    }
    async function next(n) {
      await card.getByRole("button", { name: "Next" }).click();
      await landed(n);
    }
    async function shot(n) {
      if (captures)
        await page.screenshot({
          path: join(captures, "tour-" + width + "-" + n + ".png"),
        });
    }
    async function restored(saved) {
      await page.waitForURL(saved.url);
      await page.waitForFunction(() => !document.querySelector(".tour"));
      await page.waitForFunction(({ paperAt, dockAt, focus }) => {
        const pane = Array.from(
          document.querySelectorAll('[data-reader-scroll="dock"]'),
        ).find((el) => el.getClientRects().length);
        return (
          Math.abs(
            document.querySelector('[data-reader-scroll="paper"]').scrollTop -
              paperAt,
          ) < 2 &&
          Math.abs((pane?.scrollTop ?? 0) - dockAt) < 2 &&
          (!focus ||
            document.activeElement?.getAttribute("data-dock-tab") === focus)
        );
      }, saved);
      assert.equal(await page.evaluate(() => history.length), saved.length);
    }
    try {
      await page.goto(origin);
      await page
        .locator(dock)
        .getByRole("link", { name: "Open Lean source" })
        .waitFor();
      await page.locator(dock).locator(".lg__subject").waitFor();
      await page.evaluate(() => document.fonts.ready);
      const startTab = page
        .locator('[data-dock-tab="context"][aria-selected="true"]:visible')
        .last();
      await startTab.focus();
      await page
        .locator(paper)
        .evaluate((el) => el.scrollTo({ top: 315, behavior: "instant" }));
      await page
        .locator(dock)
        .evaluate((el) => el.scrollTo({ top: 177, behavior: "instant" }));
      const saved = {
        url: page.url(),
        paperAt: await page.locator(paper).evaluate((el) => el.scrollTop),
        dockAt: await page.locator(dock).evaluate((el) => el.scrollTop),
        focus: "context",
        length: await page.evaluate(() => history.length),
      };
      assert.ok(
        saved.paperAt > 0 && saved.dockAt > 0,
        "both panes must scroll before starting",
      );
      await page.evaluate(() => {
        window.tourScrollSamples = [];
        document.addEventListener(
          "scroll",
          (e) => {
            if (
              e.target instanceof HTMLElement &&
              e.target.matches('[data-reader-scroll="paper"]') &&
              document.querySelector('.tour[data-tour-step="1"]')
            ) {
              window.tourScrollSamples.push(Math.round(e.target.scrollTop));
            }
          },
          true,
        );
      });
      await page.keyboard.press("?");
      await landed(1);
      await page.waitForFunction(
        () =>
          document.querySelector('[data-reader-scroll="paper"]').scrollTop >
          150,
      );
      if (width === 1440) {
        await page.waitForFunction(
          () =>
            new Set(window.tourScrollSamples.filter((y) => y > 0)).size >= 3,
        );
        assert.notEqual(
          await page
            .locator(".tour-ring")
            .evaluate((el) => getComputedStyle(el).animationName),
          "none",
        );
      } else {
        assert.equal(
          await page
            .locator(".tour-ring")
            .evaluate((el) => getComputedStyle(el).animationName),
          "none",
        );
        assert.equal(await page.locator(".tour-tap").count(), 0);
      }
      await shot(1);
      await next(2);
      await page.waitForFunction(() =>
        location.hash.includes("record=01-t001"),
      );
      await page.waitForFunction(() => {
        const ring = document.querySelector(".tour-ring")?.getBoundingClientRect();
        const formula = document.querySelector('[data-document="sec-list"] math[data-topic-anchor="at-01-t001"]')?.getBoundingClientRect();
        return ring && formula && ring.width >= formula.width && ring.width > 80;
      });
      await shot(2);
      await next(3);
      await page.waitForFunction(
        () =>
          location.hash.includes("anchor=") &&
          !location.hash.includes("at-01-t001"),
      );
      await next(4);
      await page.waitForFunction(() => location.hash.includes("pane=context"));
      await page
        .locator(dock)
        .locator('[data-dock-layer="annotation"]')
        .first()
        .waitFor();
      await shot(4);
      await next(5);
      const source = page.locator(
        '[data-reader-scroll="dock"] [data-inline-line="13"].is-active:visible, ' +
          'dialog.lean-view[open] [data-lean-line="13"].is-active:visible',
      ).first();
      await source.locator(".lean-t").first().waitFor();
      assert.match(await source.innerText(), /LFunction_ne_zero_of_half_lt_re/);
      assert.ok(
        await source.evaluate((el) => {
          const root = el.closest('[data-reader-scroll="dock"]');
          if (!root) return !!el.closest("dialog.lean-view[open]");
          return (
            root
              .querySelector('[data-dock-layer="annotation"]')
              .compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING &&
            el.compareDocumentPosition(
              root.querySelector('[data-dock-layer="map"]'),
            ) & Node.DOCUMENT_POSITION_FOLLOWING
          );
        }),
      );
      await shot(5);
      const center = page
        .locator(dock)
        .locator('[data-dock-layer="map"] .lg__subject');
      const before = await center.getAttribute("data-claim");
      await next(6);
      await page.waitForFunction(
        (id) =>
          Array.from(
            document.querySelectorAll('[data-dock-layer="map"] .lg__subject'),
          ).some(
            (el) =>
              el.getClientRects().length &&
              el.getAttribute("data-claim") !== id,
          ),
        before,
      );
      await shot(6);
      for (const [n, pane] of [
        [7, "map"],
        [8, "sources"],
        [9, "compare"],
      ]) {
        await next(n);
        await page.waitForFunction(
          (pane) => location.hash.includes("pane=" + pane),
          pane,
        );
        await page
          .locator(
            '[data-dock-tab="' + pane + '"][aria-selected="true"]:visible',
          )
          .last()
          .waitFor();
        await shot(n);
      }
      await next(10);
      await page.waitForFunction(() =>
        decodeURIComponent(location.hash).includes("sign-is-needed"),
      );
      await page.locator(".q-answer").waitFor();
      await shot(10);
      await card.getByRole("button", { name: "Done" }).click();
      await restored(saved);

      // Escape also restores a non-default numbered tab and its keyboard focus.
      await page.goto(new URL(record + "&pane=compare", base).href);
      const comparing = page
        .locator(
          '[role="tab"][data-dock-tab="compare"][aria-selected="true"]:visible',
        )
        .last();
      await comparing.focus();
      await page
        .locator(paper)
        .evaluate((el) => el.scrollTo({ top: 230, behavior: "instant" }));
      const compared = {
        url: page.url(),
        paperAt: await page.locator(paper).evaluate((el) => el.scrollTop),
        dockAt: await page.locator(dock).evaluate((el) => el.scrollTop),
        focus: "compare",
        length: await page.evaluate(() => history.length),
      };
      await page.keyboard.press("?");
      await landed(1);
      await next(2);
      await card.getByRole("button", { name: "Back" }).click();
      await landed(1);
      await page.keyboard.press("Escape");
      await restored(compared);
      assert.equal(await comparing.getAttribute("aria-selected"), "true");

      await page.goto(new URL("#/read/sec-sum", base).href);
      await page.locator('[data-document="sec-sum"]').waitFor();
      await page.locator('[data-tour="start"]:visible').first().click();
      await landed(1);
      if (width === 390) {
        const next = card.getByRole("button", { name: "Next", exact: true });
        await next.focus();
        await page.keyboard.press("Control+k");
        await page.getByRole("combobox", { name: "Search the paper, notes and maps" }).waitFor();
        await page.keyboard.press("Escape");
        await page.locator(".tour__next:focus").waitFor();
      }
      await card.getByRole("button", { name: "Skip tour" }).click();
      await page.waitForURL(new URL("#/read/sec-sum", base).href);
      assert.deepEqual(errors, []);
      console.log(
        "Passed all ten live tour stops and both reading-place restorations at " +
          width +
          " px.",
      );
    } catch (error) {
      console.error(
        width,
        page.url(),
        await card.getAttribute("data-tour-step").catch(() => null),
        await card.textContent().catch(() => null),
      );
      if (captures)
        await page.screenshot({
          path: join(captures, "tour-" + width + "-failure.png"),
        });
      throw error;
    } finally {
      await page.close();
    }
  }
} finally {
  await browser.close();
}
