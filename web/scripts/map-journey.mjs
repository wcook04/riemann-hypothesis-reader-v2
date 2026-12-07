/** Browser journeys for the three record graphs on a built release URL. */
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
page.on("pageerror", (e) => errors.push(e.message));
async function shot(name) {
  if (output) await page.screenshot({ path: path.join(output, name + ".png") });
}
async function getData(file) {
  return (
    await page.request.get(new URL("data/" + file + ".json", base).href)
  ).json();
}
async function verifyStepZoom(graph, selector, clicks = 1, reducedMotion = false) {
  const world = await graph.locator(selector).elementHandle();
  const watch = await world.evaluateHandle((el) => {
    const initial = new DOMMatrixReadOnly(el.style.transform).a;
    const scales = [];
    const observer = new MutationObserver(() => {
      scales.push(new DOMMatrixReadOnly(el.style.transform).a);
    });
    observer.observe(el, { attributes: true, attributeFilter: ["style"] });
    return { initial, scales, observer };
  });
  const initial = await watch.evaluate((log) => log.initial);
  const expected = initial * 1.25 ** clicks;
  await graph.getByRole("button", { name: "Zoom in", exact: true }).focus();
  for (let i = 0; i < clicks; i++) await page.keyboard.press("Enter");
  await page.waitForFunction(({ world, expected }) =>
    Math.abs(new DOMMatrixReadOnly(world.style.transform).a - expected) < 0.002,
  { world, expected });
  const steps = await watch.evaluate(({ observer, scales }) => {
    observer.disconnect();
    return scales;
  });
  await watch.dispose();
  await world.dispose();
  assert.ok(steps.every((k, i) => k >= (steps[i - 1] ?? initial) - 0.0001), JSON.stringify(steps));
  const intermediate = steps.filter((k) => k > initial + 0.01 && k < expected - 0.01);
  if (reducedMotion) assert.equal(intermediate.length, 0, JSON.stringify(steps));
  else assert.ok(new Set(intermediate).size >= 2, JSON.stringify(steps));
}
async function alignedWires(canvas) {
  // Verify the painted endpoints in screen coordinates, after the SVG and
  // the HTML cards have each received their camera transform.
  const offsets = await canvas.evaluate((graph) => {
    const world = graph.querySelector(".lg__world");
    const svg = world.querySelector(".lg__wires");
    const subject = world.querySelector(".lg__subject").getBoundingClientRect();
    const groups = [...world.querySelectorAll(".lg__group")].filter(
      (group) => group.dataset.side !== "beside",
    );
    const point = (path) => path.getPointAtLength(0).matrixTransform(path.getScreenCTM());
    return [...svg.querySelectorAll(".wire-head")].map((head, i) => {
      const group = groups[i];
      const bounds = group.getBoundingClientRect();
      const before = group.dataset.side === "before";
      const start = point(head.parentElement.querySelector(".wire"));
      const tip = point(head);
      const outer = before ? start : tip;
      return [
        Math.abs(start.x - (before ? bounds.right : subject.right)),
        Math.abs(tip.x - (before ? subject.left : bounds.left)),
        Math.abs(outer.y - (bounds.top + bounds.height / 2)),
      ];
    });
  });
  assert.ok(offsets.length > 0);
  assert.ok(offsets.every((offset) => Math.max(...offset) < 1.7),
    "Graph wires attach to their rendered cards: " + JSON.stringify(offsets));
}

try {
  let resumeTail, resumeFonts;
  const tail = new Promise((done) => {
    resumeTail = done;
  });
  const fonts = new Promise((done) => {
    resumeFonts = done;
  });
  await page.route("**/*.woff2", async (route) => {
    await fonts;
    await route.continue();
  });
  // The opening graph and introduction must render while the rest of the manuscript is still in flight.
  await page.route("**/data/section/*.json", async (route) => {
    if (
      !/\/(front|sec-list)\.json$/.test(new URL(route.request().url()).pathname)
    )
      await tail;
    await route.continue();
  });
  await page.goto(base.href, { waitUntil: "domcontentloaded" });
  const overview = page.getByRole("region", {
    name: "Proof overview",
    exact: true,
  });
  try {
    await overview.locator("[data-proof-node]").nth(13).waitFor();
    assert.equal(await overview.locator('[aria-current="location"]').count(), 0);
  } finally {
    resumeFonts();
  }
  const criterion = overview.locator(
    '[data-proof-node="thm:criterion"][data-tone]',
  );
  await criterion.waitFor();
  await page.locator('[data-document="sec-list"] p').first().waitFor();
  assert.equal(await page.locator('[data-document="sec-thmC"]').count(), 0);
  for (const name of ["argument-graph", "proof-map", "questions", "guides"]) {
    assert.equal(
      await page.evaluate(
        (suffix) =>
          performance
            .getEntriesByType("resource")
            .some((item) => item.name.endsWith("/" + suffix + ".json")),
        name,
      ),
      false,
    );
  }
  resumeTail();
  await page.unrouteAll({ behavior: "wait" });
  assert.equal(await overview.locator("[data-proof-node]").count(), 14);
  assert((await overview.locator(".dm-edge .wire-head").count()) > 0);
  const color = await getData("topics"),
    stored = color.topics.find(
      (t) => t.id === color.by.argument["thm:criterion"][0],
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
  await verifyStepZoom(overview, ".dm-world", 3);
  await overview.getByRole("button", { name: "Fit", exact: true }).click();
  await page.waitForTimeout(720);
  await overview.locator(".dm-edge").first().focus();
  await page.keyboard.press("Enter");
  await overview.locator(".dm-trace a").first().waitFor();
  await shot("opening-proof-map");
  const reader = await getData("reader");
  assert.equal(reader.overview.bySection["sec-landau"].node, "lem:landau");
  assert.equal(reader.overview.bySection["sec-sum"].exact, false);
  assert.equal(reader.overview.bySection.begin, undefined);
  await page.goto(base.href);
  await page.locator("#contents-rail").waitFor();
  await page.locator('[data-manuscript-part="sec-landau"]').waitFor();
  await page.evaluate(() => document.fonts.ready);
  const paper = page.locator("#paper");
  const column = await paper.boundingBox();
  // Real pointer input takes over from the saved position at the title page.
  await page.mouse.click(column.x + 5, column.y + column.height / 2);
  const moveReadingLine = (part) => paper.evaluate((el, id) => {
    const tools = el.querySelector(".paper-tools").getBoundingClientRect();
    const section = el.querySelector('[data-manuscript-part="' + id + '"]');
    const readingLine = tools.bottom + (el.getBoundingClientRect().bottom - tools.bottom) * 0.3;
    el.scrollTop += section.getBoundingClientRect().top - readingLine + 20;
  }, part);
  for (const [id, node] of [
    ["sec-list", "goal:rh"],
    ["sec-landau", "lem:landau"],
    ["sec-sum", reader.overview.bySection["sec-sum"].node],
    ["front", null],
  ]) {
    await moveReadingLine(id);
    if (node) {
      await page.waitForURL((url) => url.hash === "#/read/" + id);
      await overview.locator('[aria-current="location"][data-proof-node="' + node + '"]').waitFor();
      assert.equal(await overview.getAttribute("data-reader-section"), id);
      assert.equal(await page.locator(".pane-scroll").evaluate((el) => el.scrollTop), 0);
    } else {
      await page.waitForURL((url) => url.hash === "#/read/front");
      assert.equal(await overview.locator('[aria-current="location"]').count(), 0);
    }
  }
  await page.goto(base.href + "#/read/sec-list?anchor=at-intro-analytic");
  await page.locator(".dock-graph").getByRole("region", { name: "Proof overview" })
    .locator('[data-proof-node="goal:rh"][aria-current="location"]').waitFor();
  const fallback = page.locator(".dock-graph").getByRole("region", { name: "Proof overview" });
  const measureFallback = () => fallback.locator(".map-canvas").evaluate(async (canvas) => {
    for (let i = 0; i < 4; i++) await new Promise(requestAnimationFrame);
    const shape = canvas.getBoundingClientRect();
    return {
      height: shape.height,
      scale: new DOMMatrixReadOnly(canvas.querySelector(".dm-world").style.transform).a,
      fitted: Array.from(canvas.querySelectorAll(".map-card")).filter((el) => {
        const r = el.getBoundingClientRect();
        return r.top >= shape.top - 1 && r.bottom <= shape.bottom + 1 &&
          r.left >= shape.left - 1 && r.right <= shape.right + 1;
      }).length,
    };
  });
  await page.setViewportSize({ width: 1366, height: 768 });
  const tight = await measureFallback();
  await page.setViewportSize({ width: 2560, height: 1236 });
  const tall = await measureFallback();
  assert.equal(tight.fitted, 14);
  assert.equal(tall.fitted, 14);
  assert.ok(tall.height >= 500 && tall.height > tight.height + 100, JSON.stringify({ tight, tall }));
  assert.ok(tall.scale > tight.scale + 0.10, JSON.stringify({ tight, tall }));
  await shot("large-fallback-overview");
  await page.setViewportSize({ width: 1440, height: 960 });
  await page.goto(base.href + "#/read/begin");
  await overview.locator(".overview-location").getByText("References").waitFor();
  assert.equal(await overview.locator('[aria-current="location"]').count(), 0);
  await page.goto(base.href);
  const expected = reader.overview.routes;
  assert.equal(expected["passage:integral-forms-long"].label, "thm:C");
  assert.equal(expected["sec:box:corollary:1"].record, "02-n043");
  for (const [n, id] of reader.overview.nodes.entries()) {
    if (n) await page.goto(base.href);
    await overview.locator('[data-proof-node="' + id + '"]').click();
    const target = expected[id];
    await page.waitForURL((url) =>
      url.hash.startsWith("#/read/" + target.id + "?"),
    );
    const params = new URLSearchParams(new URL(page.url()).hash.split("?")[1]);
    assert.equal(
      params.get(target.label ? "label" : "record"),
      target.label ?? target.record,
    );
    assert.equal(await page.locator("#map-main").count(), 0);
    const selector = target.label
      ? '[data-document="' +
        target.id +
        '"] :is([id="loc-' +
        target.label +
        '"],[id="' +
        target.label +
        '"])'
      : '[data-document="' +
        target.id +
        '"] button[data-anchor="' +
        target.anchor +
        '"]';
    await page.waitForFunction((selector) => {
      const el = document.querySelector(selector),
        paper = document.querySelector("#paper");
      if (!el || !paper) return false;
      const target = el.getBoundingClientRect(),
        area = paper.getBoundingClientRect();
      return target.top >= area.top && target.top < area.bottom;
    }, selector);
    if (id === "lem:landau") {
      await page.goBack();
      await overview.waitFor();
    }
  }
  // A cold link late in the paper must land ahead of earlier requests, then
  // keep its reading line when those sections are inserted.
  const deep = await browser.newPage({
    viewport: { width: 1440, height: 900 },
  });
  let releaseEarlier;
  const earlier = new Promise((resolve) => {
    releaseEarlier = resolve;
  });
  await deep.route("**/data/section/*.json", async (request) => {
    const file = new URL(request.request().url()).pathname;
    if (!/\/(front|sec-list|sec-thmC)\.json$/.test(file)) await earlier;
    await request.continue();
  });
  try {
    await deep.goto(base.href + "#/read/sec-thmC?label=thm%3AC");
    const theorem = deep.locator('[data-document="sec-thmC"] [id="loc-thm:C"]');
    await theorem.waitFor({ state: "attached" });
    await deep
      .locator('[data-document="sec-list"] p')
      .first()
      .waitFor({ state: "attached" });
    await deep.evaluate(() => document.fonts.ready);
    await deep.waitForFunction(() => {
      const target = document.getElementById("loc-thm:C");
      const bounds = target.getBoundingClientRect();
      const controls = document.querySelector(".paper-tools").getBoundingClientRect();
      return document.activeElement === target &&
        bounds.top >= controls.bottom &&
        bounds.top < innerHeight;
    });
    await deep.evaluate(async () => {
      await new Promise(requestAnimationFrame);
      await new Promise(requestAnimationFrame);
    });
    const before = await theorem.evaluate(
      (el) => el.getBoundingClientRect().top,
    );
    assert.equal(await deep.locator('[data-document="sec-landau"]').count(), 0);
    releaseEarlier();
    await deep.unrouteAll({ behavior: "wait" });
    await deep
      .locator('[data-document="sec-landau"] p')
      .first()
      .waitFor({ state: "attached" });
    // Earlier sections and their math have arrived. The focused reading line
    // should still be in the same place after the layout has settled.
    const after = await theorem.evaluate(async (target) => {
      let previous = target.getBoundingClientRect().top;
      let stable = 0;
      for (let frame = 0; frame < 30 && stable < 6; frame++) {
        await new Promise(requestAnimationFrame);
        const top = target.getBoundingClientRect().top;
        stable = Math.abs(previous - top) < 1 ? stable + 1 : 0;
        previous = top;
      }
      return previous;
    });
    assert.ok(Math.abs(after - before) < 28, `Target moved from ${before} to ${after}`);
  } finally {
    releaseEarlier();
    await deep.close();
  }
  await page.goto(base.href);
  await overview.getByRole("link", { name: /Whole map/ }).click();
  await page.locator(".m-selected h2").waitFor();
  for (const [kind, tab, file, start] of [
    ["argument", "Argument", "argument-graph", "thm:criterion"],
    ["proof", "Proof map", "proof-map", "thm:criterion"],
    ["evidence", "Evidence", "evidence-graph", "anchor:thm:criterion"],
  ]) {
    await page
      .getByRole("navigation", { name: "Proof maps" })
      .getByRole("link", { name: tab, exact: true })
      .click();
    const raw = await getData("record/" + file),
      ids = new Set([
        ...(raw.nodes || []).map((n) => n.id),
        ...raw.edges.flatMap((e) => [e.from, e.to]),
      ]);
    await page.waitForFunction(
      (n) => document.querySelectorAll(".m-index ul a").length === n,
      ids.size,
    );
    await page
      .locator('.m-selected .lg__subject[data-claim="' + start + '"]')
      .waitFor();
    assert.equal(
      await page.locator(".m-edge").count(),
      raw.edges.filter((e) => e.from === start || e.to === start).length,
    );
    const lg = page.locator(".m-selected .lg");
    await lg.locator(".wire-head").first().waitFor({ state: "attached" });
    await verifyStepZoom(lg, ".lg__world");
    await lg.getByRole("button", { name: "Fit", exact: true }).click();
    await shot(kind + "-focus");
    await page.getByRole("button", { name: "Whole map", exact: true }).click();
    const whole = page.locator(".m-whole");
    const plot = whole.locator(".map-canvas");
    await plot.locator(".map-card").first().waitFor({ state: "attached" });
    assert.equal(await plot.locator(".map-card").count(), ids.size);
    if (kind === "argument") await verifyStepZoom(whole, ".dm-world", 3);
    const incident = raw.edges.filter(
      (e) => e.to === start || e.from === start,
    );
    assert.equal(await plot.locator(".dm-edge").count(), incident.length);
    await whole.getByLabel("All connections").check();
    await page.waitForFunction(
      (n) => document.querySelectorAll(".m-whole .dm-edge").length === n,
      raw.edges.length,
    );
    await whole.getByLabel("All connections").uncheck();
    await plot.locator(".dm-edge").first().focus();
    await page.keyboard.press("Enter");
    await whole
      .getByRole("complementary", { name: "Selected connection" })
      .waitFor();
    await whole
      .getByRole("searchbox", { name: "Find on this map" })
      .fill("Landau");
    await whole.locator(".dm-results button").first().click();
    await whole.locator(".m-over-caption").getByRole("link").waitFor();
    await shot(kind + "-whole");
    await whole.getByRole("link", { name: "Open selected step" }).click();
    await page.locator(".lg__subject").waitFor();
    assert.match(page.url(), /#map\//);
  }
  await page.setViewportSize({ width: 390, height: 844 });
  for (const kind of ["argument", "proof", "evidence"]) {
    await page.goto(base.href + "#map/" + kind);
    const graph = page.locator(".m-selected .lg");
    await page
      .locator('.m-tabs a[aria-current="page"][href="#map/' + kind + '"]')
      .waitFor();
    await graph
      .locator(
        '.lg__subject[data-claim="' +
          (kind === "evidence" ? "anchor:thm:criterion" : "thm:criterion") +
          '"]',
      )
      .waitFor();
    const peer = graph.locator(".lg__card:not(.lg__subject)").first();
    await peer.click();
    await page.waitForFunction(
      (k) => location.hash.startsWith("#map/" + k + "/"),
      kind,
    );
    await page.getByRole("button", { name: "Whole map", exact: true }).click();
    const plot = page.locator(".m-whole .map-canvas");
    await plot.locator(".map-card").first().waitFor({ state: "attached" });
    await plot.focus();
    await page.keyboard.press("+");
    await page.keyboard.press("ArrowLeft");
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    );
    await shot(kind + "-phone");
  }
  await page.emulateMedia({ reducedMotion: "reduce" });
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: width === 390 ? 844 : 960 });
    const sparseURL =
      base.href +
      "#/read/sec-landau?owner=sec-landau&anchor=at-02-n002&record=02-n002";
    await page.goto(sparseURL);
    const sparse = page.locator(".m-preview .lg").first();
    await sparse.locator(".lg__subject").waitFor();
    await sparse.locator(".lg__edge").first().waitFor({ state: "attached" });
    const measure = (canvas) => canvas.evaluate((el) => el.clientHeight);
    await page.waitForFunction(
      () =>
        document
          .querySelector(".m-preview .local-map")
          ?.style.getPropertyValue("--passage-map-height") !== "0px",
    );
    const sparseHeight = await measure(sparse);
    assert.equal(await sparse.locator(".lg__card").count(), 3);
    if (width === 1440) {
      await verifyStepZoom(sparse, ".lg__world", 1, true);
      await sparse.getByRole("button", { name: "Fit", exact: true }).click();
    }
    await alignedWires(sparse);
    assert(
      sparseHeight >= 85 && sparseHeight <= 145,
      "Landau canvas " + sparseHeight + "px at " + width,
    );
    await shot("landau-fit-" + width);
    await page.goto(
      base.href + "#/read/sec-list?anchor=at-01-t001&record=01-t001",
    );
    const inline = page
      .getByRole("region", { name: "Passage map", exact: true })
      .first();
    const subject = inline.locator(".lg__subject");
    await subject.waitFor();
    assert.equal(
      await subject.getAttribute("data-claim"),
      "lean:Main.dirichlet",
    );
    assert.equal(await inline.getAttribute("data-map-via"), "selected-tie");
    const line = inline.locator(".lg__edge").first();
    await line.focus();
    await page.keyboard.press("Enter");
    const edgeGroup = (await line.getAttribute("aria-label")).replace(/^Inspect /, "");
    const disclosure = inline.getByRole("button", { name: edgeGroup, exact: true });
    if (await disclosure.count()) {
      assert.equal(await disclosure.getAttribute("aria-expanded"), "true");
      await disclosure.click();
    } else {
      await inline.locator(".lg__card:focus").waitFor();
    }
    await inline.locator(".lg__card:not(.lg__subject)").first().click();
    await inline.getByRole("button", { name: "Back to passage" }).click();
    assert.equal(
      await subject.getAttribute("data-claim"),
      "lean:Main.dirichlet",
    );
    const busyHeight = await measure(inline.locator(".lg"));
    assert(
      busyHeight > sparseHeight + 50,
      "The busier graph must be granted additional space",
    );
    await inline.scrollIntoViewIfNeeded();
    await shot("inline-" + width);
    const selectedPaper = page.url();
    await inline.locator(".lg__card:not(.lg__subject)").first().click();
    await inline.getByRole("link", { name: "Open this step" }).click();
    await page.locator(".m-selected h2").waitFor();
    await page.getByRole("button", { name: "Back to paper" }).click();
    await page.waitForURL(selectedPaper);
    await inline
      .locator('.lg__subject[data-claim="lean:Main.dirichlet"]')
      .waitFor();
  }
  for (const width of [1920, 390]) {
    await page.setViewportSize({ width, height: width === 390 ? 844 : 1080 });
    await page.goto(new URL("#/read/sec-box?anchor=at-02-n034&record=02-t037&pane=map", base).href);
    const graph = page.getByRole("group", { name: "Passage graph" });
    const supported = graph.getByRole("button", { name: "Supported by", exact: true });
    const partial = graph.getByRole("button", { name: "Compared with · partial", exact: true });
    const members = (header) => header.evaluate((el) =>
      Array.from(el.closest(".lg__group").querySelectorAll(".lg__card"), (card) => card.textContent.trim()));
    await supported.waitFor();
    assert.equal(await graph.getByRole("button", { name: /^All \d+ links$/ }).count(), 0);
    assert.equal(await graph.getByText("Other outgoing links", { exact: true }).count(), 0);
    assert.equal((await members(supported)).length, 3);
    await supported.press("Enter");
    assert.equal(await supported.getAttribute("aria-expanded"), "true");
    assert.equal((await members(supported)).length, 4);
    assert.ok((await members(supported)).includes("The centred prime remainder"));
    await supported.press("Space");
    assert.equal(await supported.getAttribute("aria-expanded"), "false");
    assert.deepEqual(await members(partial), []);
    await partial.press("Enter");
    assert.equal(await partial.getAttribute("aria-expanded"), "true");
    assert.equal((await members(partial)).length, 3);
    assert.equal(await page.getByRole("region", { name: /^Connections for / }).count(), 0);
    await shot("expandable-evidence-" + width);
  }
  // In Context the annotation, its Lean source and the graph share the pane. A group opening in
  // place keeps the graph's frame and the Lean viewport; the camera keeps the heading still for
  // the first frame, then shows every card of the group, and a fold returns to the first view.
  for (const [width, height, reducedMotion] of [
    [1920, 1080, "no-preference"], [768, 1024, "no-preference"], [390, 844, "no-preference"], [1920, 1080, "reduce"],
  ]) {
    await page.emulateMedia({ reducedMotion });
    await page.setViewportSize({ width, height });
    await page.goto(new URL("#/read/sec-box?anchor=at-02-n034&record=02-t037", base).href);
    const graph = page.getByRole("group", { name: "Passage graph" }).first();
    const partial = graph.getByRole("button", { name: "Compared with · partial", exact: true });
    await partial.waitFor();
    await partial.scrollIntoViewIfNeeded();
    await partial.evaluate((el) => el.focus({ preventScroll: true }));
    await page.waitForTimeout(300);
    const layout = () => partial.evaluate((head) => {
      const stage = head.closest(".lg");
      const lean = document.querySelector(".inline-lean__source");
      const box = (el) => el?.getBoundingClientRect();
      const frame = box(stage);
      const cards = [...head.closest(".lg__group").querySelectorAll(".lg__card")].map(box);
      const tools = box(stage.querySelector(".lg__tools"));
      return {
        graph: Math.round(frame.height),
        graphTop: Math.round(frame.top),
        lean: lean?.clientHeight,
        leanTop: lean && Math.round(box(lean).top),
        head: Math.round(box(head).top),
        scale: new DOMMatrixReadOnly(stage.querySelector(".lg__world").style.transform).a,
        cards: cards.length,
        inside: cards.every((r) => r.top >= frame.top - 1 && r.bottom <= frame.bottom + 1 &&
          r.left >= frame.left - 1 && r.right <= frame.right + 1 &&
          !(r.bottom > tools.top && r.right > tools.left)),
      };
    });
    const settle = () => page.waitForTimeout(450);
    const start = await layout();
    // Each painted frame's heading position, from the click until the camera rests.
    const path = await partial.evaluate((head) => new Promise((done) => {
      const tops = [head.getBoundingClientRect().top];
      head.click();
      const step = () => {
        tops.push(head.getBoundingClientRect().top);
        if (tops.length < 30) requestAnimationFrame(step);
        else done(tops.map((top) => Math.round(top - tops[0])));
      };
      requestAnimationFrame(step);
    }));
    const moves = new Set(path.slice(1, -1).filter((top) => top !== path.at(-1)));
    if (reducedMotion === "reduce") assert.equal(moves.size, 0, `reduced motion glided: ${path}`);
    else {
      assert.ok(Math.abs(path[1]) <= 1, `heading jumped on activation at ${width}: ${path}`);
      // A move, when the group needs one, is a glide in one direction.
      const steps = path.slice(1).map((top, i) => top - path[i]).filter(Boolean);
      assert.ok(steps.every((d) => Math.sign(d) === Math.sign(steps[0])), `heading wandered at ${width}: ${path}`);
    }
    await settle();
    const open = await layout();
    assert.equal(await partial.getAttribute("aria-expanded"), "true");
    const held = (a, b, what) => {
      assert.equal(a.graph, b.graph, `${what}: graph ${a.graph} -> ${b.graph}px at ${width}`);
      assert.equal(a.graphTop, b.graphTop, `${what}: graph top moved at ${width}`);
      assert.equal(a.lean, b.lean, `${what}: Lean viewport ${a.lean} -> ${b.lean}px at ${width}`);
      assert.equal(a.leanTop, b.leanTop, `${what}: Lean source moved at ${width}`);
    };
    held(start, open, "open");
    assert.equal(open.cards, 3);
    assert.ok(open.inside, `an opened card is outside the frame at ${width}`);
    await alignedWires(graph);
    await shot("context-open-" + width);
    await page.keyboard.press("Enter");
    await settle();
    const closed = await layout();
    held(start, closed, "close");
    assert.ok(Math.abs(closed.head - start.head) <= 1, `heading ${start.head} -> ${closed.head} after a fold at ${width}`);
    for (let i = 0; i < 7; i++) await page.keyboard.press(i % 2 ? "Space" : "Enter");
    await settle();
    assert.equal(await partial.getAttribute("aria-expanded"), "true");
    const rapid = await layout();
    held(start, rapid, "rapid toggles");
    assert.ok(rapid.inside, `an opened card is outside the frame after rapid toggles at ${width}`);
    // A reader's own zoom while the group is open is kept through the fold.
    await graph.evaluate((el) => el.focus({ preventScroll: true }));
    await page.keyboard.press("+");
    await settle();
    const zoomed = (await layout()).scale;
    await partial.evaluate((el) => el.focus({ preventScroll: true }));
    await page.keyboard.press("Enter");
    await settle();
    const folded = await layout();
    held(start, folded, "fold after zoom");
    assert.ok(Math.abs(folded.scale - zoomed) < 0.002, `zoom ${zoomed} -> ${folded.scale} after a fold`);
  }
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.setViewportSize({ width: 1920, height: 1080 });
  await page.goto(new URL("#/read/sec-sum", base).href);
  const summary = page.getByRole("group", { name: "Passage graph" }).first();
  await summary.locator(".lg__label", { hasText: /^Used by/ }).first().waitFor();
  await alignedWires(summary);
  await page.setViewportSize({ width: 1920, height: 1080 });
  await page.goto(new URL("#map/evidence/anchor%3Apassage%3Alower-bound", base).href);
  const large = page.getByRole("button", { name: "Lean comparisons · input", exact: true });
  await large.click();
  const roster = page.getByRole("region", { name: "Connections for Lean comparisons · input" });
  await roster.waitFor();
  assert.equal(await roster.getByRole("listitem").count(), 12);
  await page.keyboard.press("Escape");
  await roster.waitFor({ state: "detached" });
  assert.ok(await large.evaluate((el) => document.activeElement === el));
  assert.deepEqual(errors, []);
  console.log(
    "Donor proof overview, focused and whole canvases for all three graphs, every node and relation, camera, edge inspection, colours, local navigation and mobile passed.",
  );
} finally {
  await browser.close();
}
