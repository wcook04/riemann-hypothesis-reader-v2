import {
  memo,
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
  type RefObject,
} from "react";
import { createPortal } from "react-dom";
import type { Page, Index } from "./api";
import { useTopics } from "./topics/useTopics";
import { decoratePaper } from "./topics/Topics";
import { fitWideMath } from "./mathFit";
import { useReferenceInset } from "./references/RefInset";
import { resolveLinks } from "./navigation";

// Keep source HTML stable when a selection or inset changes. The extra slot
// is always a sibling of the paragraph/display, never a child of a formula.
export const Paper = memo(function Paper({
  page,
  index,
}: {
  page: Page;
  index: Index;
}) {
  const topics = useTopics();
  const ref = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.innerHTML = page.html;
    resolveLinks(el, index);
    for (const mark of el.querySelectorAll<HTMLButtonElement>(
      "button[data-anchor]",
    )) {
      const g = page.anchors[mark.dataset.anchor!];
      if (!g) continue;
      const labels = g.records.map(
        (id) =>
          ({ notes: "Note", ties: "Lean", literature_ties: "Literature" })[
            page.records[id].kind
          ],
      );
      const count = labels.length + g.expansions.length;
      const title = [...labels, ...g.expansions.map(() => "Expansion")].join(
        ", ",
      );
      mark.textContent =
        count === 1
          ? g.expansions.length
            ? "+ Detail"
            : labels[0]
          : (g.expansions.length ? "+ " : "") + count;
      mark.classList.toggle("has-expansion", g.expansions.length > 0);
      mark.setAttribute("aria-label", `Open ${title} at this passage`);
      mark.title = title;
    }
    return fitWideMath(el);
  }, [page, index]);
  useLayoutEffect(() => {
    if (ref.current && topics) return decoratePaper(ref.current, page, topics);
  }, [topics, page]);
  const inset = useReferenceInset(ref, page, index);
  return (
    <>
      <div ref={ref} className="prose" data-document={page.id} />
      {inset}
    </>
  );
});

export function marker(owner: string, id: string): HTMLElement | null {
  return document.querySelector(
    `[data-document="${CSS.escape(owner)}"] button[data-anchor="${CSS.escape(id)}"]`,
  );
}
// The top of the paper's reading area: below its sticky tools, above its end.
function paperView() {
  const paper = document.getElementById("paper");
  if (!paper) return undefined;
  const box = paper.getBoundingClientRect();
  const tools = paper.querySelector(".paper-tools")?.getBoundingClientRect();
  return { paper, top: Math.max(box.top, tools?.bottom ?? box.top), box };
}
export function markerInView(mark: HTMLElement | null) {
  const view = paperView();
  if (!mark || !view) return false;
  const r = mark.getBoundingClientRect();
  return r.height > 0 && r.top >= view.top && r.bottom <= view.box.bottom;
}
// Bring the source marker of a side-by-side expansion back into the paper
// without moving the paper when the reader can already see it.
export function revealMarker(mark: HTMLElement | null, focus = true) {
  const view = paperView();
  if (!mark || !view) return;
  if (!markerInView(mark)) {
    const bounds = mark.getBoundingClientRect();
    view.paper.scrollTop +=
      (bounds.top + bounds.bottom - view.top - view.box.bottom) / 2;
  }
  if (focus) mark.focus({ preventScroll: true });
}

// A subdued, non-interactive line from a + Detail marker to the expansion
// beside the paper. The geometry is the archive LocalGraph's measured
// connector (archive/Neighborhood.tsx, measure): a cubic from the source's
// edge to an arrowhead at the target's edge, here in viewport coordinates
// and preceded by a hairline that continues the marker's own underline to the
// edge of the text column, so it never crosses a line of type.
export function ExpansionTether({
  owner,
  anchor,
  panel,
}: {
  owner: string;
  anchor: string;
  panel: RefObject<HTMLElement | null>;
}) {
  const svg = useRef<SVGSVGElement>(null);
  const wire = useRef<SVGPathElement>(null);
  const head = useRef<SVGPathElement>(null);
  useLayoutEffect(() => {
    const view = paperView();
    if (!view) return;
    const { paper } = view;
    let frame = 0;
    const draw = () => {
      frame = 0;
      const shown = svg.current;
      const now = paperView();
      const mark = marker(owner, anchor);
      const box = panel.current?.getBoundingClientRect();
      if (!shown || !wire.current || !head.current) return;
      const m = mark?.getBoundingClientRect();
      const y1 = m ? m.bottom - 0.5 : 0;
      if (
        !now ||
        !m ||
        !box ||
        !m.height ||
        m.top < now.top ||
        y1 > now.box.bottom ||
        m.right + 12 > box.left
      ) {
        shown.style.visibility = "hidden";
        return;
      }
      const text = mark!.closest(".prose")?.getBoundingClientRect();
      const x1 = m.right;
      const edge = Math.max(
        x1,
        Math.min(text ? text.right + 6 : x1, now.box.right - 8),
      );
      const x2 = box.left - 1;
      const y2 = Math.min(Math.max(y1, box.top + 28), box.bottom - 28);
      const end = x2 - 6,
        middle = (edge + end) / 2;
      const p = (x: number, y: number) => x.toFixed(1) + " " + y.toFixed(1);
      wire.current.setAttribute(
        "d",
        "M" +
          p(x1, y1) +
          " L" +
          p(edge, y1) +
          " C" +
          p(middle, y1) +
          " " +
          p(middle, y2) +
          " " +
          p(end - 2, y2) +
          " L" +
          p(end, y2),
      );
      head.current.setAttribute(
        "d",
        "M" +
          p(x2, y2) +
          " L" +
          p(end, y2 - 3.5) +
          " L" +
          p(end, y2 + 3.5) +
          " Z",
      );
      shown.style.visibility = "";
    };
    const redraw = () => {
      if (!frame) frame = requestAnimationFrame(draw);
    };
    const resize = new ResizeObserver(redraw);
    resize.observe(paper);
    for (const part of paper.children) resize.observe(part);
    if (panel.current) resize.observe(panel.current);
    paper.addEventListener("scroll", redraw, { passive: true });
    window.addEventListener("resize", redraw);
    document.fonts.ready.then(redraw);
    draw();
    return () => {
      cancelAnimationFrame(frame);
      resize.disconnect();
      paper.removeEventListener("scroll", redraw);
      window.removeEventListener("resize", redraw);
    };
  }, [owner, anchor, panel]);
  return createPortal(
    <svg
      ref={svg}
      className="expansion-tether"
      aria-hidden="true"
      focusable="false"
      style={{ visibility: "hidden" }}
    >
      <path ref={wire} className="expansion-tether__wire" />
      <path ref={head} className="expansion-tether__head" />
    </svg>,
    document.body,
  );
}

export function Insertion({
  page,
  anchor,
  children,
  kind,
}: {
  page: Page;
  anchor: string;
  children: ReactNode;
  kind: "expansion" | "evidence";
}) {
  const [slot, setSlot] = useState<HTMLDivElement | null>(null);
  useLayoutEffect(() => {
    const mark = marker(page.id, anchor);
    if (!mark) return;
    const parent = mark.closest("[data-document]")!;
    let block: Element = mark;
    while (
      block.parentElement &&
      block.parentElement !== parent &&
      !/^(P|LI|SECTION|DIV|TABLE|BLOCKQUOTE|H[1-6])$/.test(block.tagName)
    )
      block = block.parentElement;
    if (block.closest("table")) block = block.closest("table")!;
    const target = document.createElement("div");
    target.className = "insert insert--" + kind;
    block.after(target);
    setSlot(target);
    return () => {
      target.remove();
      setSlot(null);
    };
  }, [page, anchor, kind]);
  return slot ? createPortal(children, slot) : null;
}
