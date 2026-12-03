import {
  memo,
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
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
export function labelMarker(owner: string, label: string): HTMLElement | null {
  const root = document.querySelector(`[data-document="${CSS.escape(owner)}"]`);
  return root?.querySelector<HTMLElement>("#" + CSS.escape("loc-" + label)) ??
    root?.querySelector<HTMLElement>("#" + CSS.escape(label)) ?? null;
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
