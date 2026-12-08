// The shared Navier–Stokes, Euler and RH reader groups phrase fragments into
// physical lines. Adapted from site/src/reader/page/statements.ts at 9d1af384
// (Apache-2.0). Each strip uses the same source ID and topic as its printed words.
interface Fragment {
  block: HTMLElement | null;
  key: string;
  tone: string;
  top: number;
  bottom: number;
  left: number;
}

/** Inline boxes on a baseline can differ in height, especially around inline mathematics. */
function visualLines(fragments: Fragment[]) {
  const lines: Fragment[][] = [];
  let line: Fragment[] = [];
  let commonTop = 0,
    commonBottom = 0;
  fragments.sort(
    (a, b) => a.top + a.bottom - (b.top + b.bottom) || a.left - b.left,
  );
  for (const f of fragments) {
    // Require a substantial common vertical slice. A tall fraction must not join two adjacent lines.
    const overlap =
      Math.min(commonBottom, f.bottom) - Math.max(commonTop, f.top);
    if (
      !line.length ||
      overlap < Math.min(commonBottom - commonTop, f.bottom - f.top) / 2
    ) {
      line = [];
      lines.push(line);
      commonTop = f.top;
      commonBottom = f.bottom;
    } else {
      commonTop = Math.max(commonTop, f.top);
      commonBottom = Math.min(commonBottom, f.bottom);
    }
    line.push(f);
  }
  const placed = lines.map((words) => {
    words.sort((a, b) => a.left - b.left);
    let top = Infinity,
      bottom = -Infinity;
    for (const word of words) {
      top = Math.min(top, word.top);
      bottom = Math.max(bottom, word.bottom);
    }
    return { words, top, bottom, joinsAbove: false, joinsBelow: false };
  });
  const leading = new Map<HTMLElement, number>();
  for (let i = 1; i < placed.length; i++) {
    const above = placed[i - 1],
      below = placed[i];
    const blocks = new Set(above.words.map((f) => f.block));
    const block = below.words.find(
      (f) => f.block && blocks.has(f.block),
    )?.block;
    if (!block) continue;
    let lineHeight = leading.get(block);
    if (lineHeight === undefined) {
      lineHeight =
        parseFloat(getComputedStyle(block).lineHeight) ||
        (below.bottom - below.top) * 1.25;
      leading.set(block, lineHeight);
    }
    // getClientRects describes the ink box, without its leading. Share the intervening leading
    // between two adjacent marked lines in the same block. A whole unmarked line stays clear.
    const gap = below.top - above.bottom;
    if (
      gap >
      Math.max(
        lineHeight * 0.45,
        lineHeight -
          Math.min(above.bottom - above.top, below.bottom - below.top) +
          2,
      )
    )
      continue;
    const edge = (above.bottom + below.top) / 2;
    above.bottom = below.top = edge;
    above.joinsBelow = below.joinsAbove = true;
  }
  return placed;
}

type Section = { words: Element[]; layer?: HTMLElement; near: boolean };
const sections = new Map<HTMLElement, Section>();
const dirty = new Set<HTMLElement>();
let near: IntersectionObserver | undefined,
  size: ResizeObserver | undefined,
  frame = 0;

function measure(section: HTMLElement, state: Section) {
  const top = section.getBoundingClientRect().top;
  const fragments: Fragment[] = [];
  for (const word of state.words) {
    const key = word.getAttribute("data-topic-anchor")!;
    const tone = word.getAttribute("data-tone")!;
    const block = word.closest<HTMLElement>(
      'p,li,td,th,blockquote,figcaption,.rh-math[data-display="block"]',
    );
    for (const r of word.getClientRects()) {
      if (r.width && r.height)
        fragments.push({
          block,
          key,
          tone,
          top: r.top - top,
          bottom: r.bottom - top,
          left: r.left,
        });
    }
  }
  return visualLines(fragments);
}

function draw(
  root: HTMLElement,
  state: Section,
  lines: ReturnType<typeof measure>,
) {
  const layer = state.layer ?? document.createElement("div");
  if (!state.layer) {
    layer.className = "part__ticks";
    layer.setAttribute("aria-hidden", "true");
    state.layer = layer;
    root.append(layer);
  }
  const fragment = document.createDocumentFragment();
  for (const line of lines) {
    const tick = document.createElement("span");
    tick.className = "tick";
    tick.style.top = Math.round(line.top) + "px";
    tick.style.height =
      Math.max(1, Math.round(line.bottom) - Math.round(line.top)) + "px";
    if (line.joinsAbove) tick.dataset.joinsAbove = "";
    if (line.joinsBelow) tick.dataset.joinsBelow = "";
    const bands = new Map<string, Fragment>();
    for (const f of line.words) if (!bands.has(f.tone)) bands.set(f.tone, f);
    for (const [tone, owner] of bands) {
      const band = document.createElement("span");
      band.dataset.tone = tone;
      band.dataset.topicAnchor = owner.key;
      tick.append(band);
    }
    fragment.append(tick);
  }
  layer.replaceChildren(fragment);
}

function schedule(el: HTMLElement) {
  if (!sections.get(el)?.near) return;
  dirty.add(el);
  if (frame) return;
  frame = requestAnimationFrame(() => {
    frame = 0;
    const renders = [];
    for (const section of dirty) {
      const state = sections.get(section);
      if (state?.near)
        renders.push({ section, state, lines: measure(section, state) });
    }
    dirty.clear();
    for (const { section, state, lines } of renders)
      draw(section, state, lines);
  });
}

/** Match the donor's near-page policy: measure only within 900px of the paper viewport. */
export function installStatementTicks(root: HTMLElement, words: Element[]) {
  if (!words.length) return () => {};
  if (!near) {
    near = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          const el = entry.target as HTMLElement,
            state = sections.get(el);
          if (!state) continue;
          state.near = entry.isIntersecting;
          if (state.near) {
            size?.observe(el);
            schedule(el);
          } else size?.unobserve(el);
        }
      },
      { root: root.closest("#paper"), rootMargin: "900px 0px" },
    );
    size = new ResizeObserver((entries) => {
      for (const entry of entries) schedule(entry.target as HTMLElement);
    });
    document.fonts?.ready.then(() => {
      for (const el of sections.keys()) schedule(el);
    });
  }
  const state: Section = { words, near: false };
  sections.set(root, state);
  near.observe(root);
  return () => {
    near?.unobserve(root);
    size?.unobserve(root);
    dirty.delete(root);
    sections.delete(root);
    state.layer?.remove();
    if (!sections.size) {
      near?.disconnect();
      near = undefined;
      size?.disconnect();
      size = undefined;
      cancelAnimationFrame(frame);
      frame = 0;
    }
  };
}
