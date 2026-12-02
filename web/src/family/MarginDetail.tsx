// One quiet card in the paper's spare right margin: the expansion behind the
// nearest + Detail to the reading line, with its authored title and opening
// sentence, and a path to the full expansion beside the paper. Placement reuses
// ExpansionTether's measured viewport geometry (Paper.tsx): it is fixed over
// the margin, never in the manuscript's flow, so it cannot reflow the text.
import {
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import type { Index, Page } from "../api";
import { useFile } from "../api";
import { marker } from "../Paper";
import { visibleSection } from "./manuscript";
import type { PassagePick } from "./useFollow";

// The card needs a readable column and must keep clear of the text and the
// paper's scrollbar on both sides.
const CARD_MIN = 216,
  CARD_MAX = 300,
  GAP = 28,
  EDGE = 18,
  LEAD_DWELL = 420;

type Pages = Record<string, Page | undefined>;
type Spot = { owner: string; anchor: string };

// The pinned or followed mark when it carries an expansion; otherwise the
// + Detail in the manuscript (not an open expansion) nearest the reading line.
function nearestDetail(
  paper: HTMLElement,
  pages: Pages,
  pick: PassagePick | null,
  pinned: boolean,
  top: number,
  bottom: number,
): Spot | null {
  const visible = (mark: HTMLElement | null) => {
    const r = mark?.getBoundingClientRect();
    return r && r.height && r.bottom >= top + 8 && r.top <= bottom - 40
      ? r
      : null;
  };
  if (
    pick &&
    pages[pick.owner]?.anchors[pick.anchor]?.expansions.length &&
    visible(marker(pick.owner, pick.anchor))
  )
    return pick;
  if (pinned) return null;
  const owner = visibleSection(paper);
  if (!owner || !pages[owner]) return null;
  const part = paper.querySelector(
    '[data-manuscript-part="' + CSS.escape(owner) + '"]',
  );
  if (!part) return null;
  const line = top + (bottom - top) * 0.3;
  // As in useFollow: the last + Detail at or above the reading line, else the
  // first one visible below it. Scrolling therefore advances in one direction
  // and never alternates between two neighbouring marks.
  let above: HTMLElement | null = null,
    below: HTMLElement | null = null;
  for (const mark of part.querySelectorAll<HTMLElement>(
    "button.reader-anchor.has-expansion",
  )) {
    const r = visible(mark);
    if (!r) continue;
    if (r.top <= line) above = mark;
    else if (!below) below = mark;
  }
  const mark = above ?? below;
  return mark?.dataset.anchor ? { owner, anchor: mark.dataset.anchor } : null;
}

// The expansion's own first paragraph, when it is ordinary prose with inline
// formulae; a displayed equation stays in the full expansion.
function lead(html: string) {
  const holder = document.createElement("div");
  holder.innerHTML = html;
  const p = holder.querySelector("p");
  if (!p) return "";
  // Keep the authored words before a displayed formula; the formula itself
  // and what follows it are left to the full expansion.
  const display = p.querySelector('math[display="block"],table,figure');
  if (display) {
    let node: Element = display;
    while (node !== p) {
      while (node.nextSibling) node.nextSibling.remove();
      node = node.parentElement!;
    }
    display.remove();
    if (!p.textContent?.trim()) return "";
    p.append(" …");
  }
  for (const el of p.querySelectorAll("a,button,[id]")) {
    if (el.tagName === "BUTTON") el.remove();
    else if (el.tagName === "A") el.replaceWith(...el.childNodes);
    else el.removeAttribute("id");
  }
  return p.innerHTML;
}

export function MarginDetail({
  pages,
  index,
  pick,
  pinned,
  onOpen,
}: {
  pages: Pages;
  index: Index;
  pick: PassagePick | null;
  pinned: boolean;
  onOpen(id: string): void;
}) {
  const card = useRef<HTMLElement>(null);
  const [spot, setSpot] = useState<Spot | null>(null);
  const [dismissed, setDismissed] = useState<string | null>(null);
  const [settled, setSettled] = useState<string | null>(null);
  const reading = useRef({ pages, pick, pinned });
  reading.current = { pages, pick, pinned };
  const redrawRef = useRef(() => {});
  const key = spot && spot.owner + " " + spot.anchor;

  // Follow scroll and size without React state on every frame: only a change
  // of mark or of margin room re-renders; the position is written directly.
  useLayoutEffect(() => {
    const paper = document.getElementById("paper");
    if (!paper) return;
    let frame = 0;
    const place = () => {
      frame = 0;
      const prose = paper.querySelector<HTMLElement>(
        ".prose[data-document]",
      );
      const box = paper.getBoundingClientRect();
      const text = prose?.getBoundingClientRect();
      const inner = box.left + paper.clientLeft + paper.clientWidth;
      const spare = text ? inner - text.right - GAP - EDGE : 0;
      const fits = !!text && text.width > 0 && spare >= CARD_MIN;
      const top =
        paper.querySelector(".paper-tools")?.getBoundingClientRect().bottom ??
        box.top;
      const { pages, pick, pinned } = reading.current;
      const next = fits
        ? nearestDetail(paper, pages, pick, pinned, top, box.bottom)
        : null;
      setSpot((prev) =>
        prev?.owner === next?.owner && prev?.anchor === next?.anchor
          ? prev
          : next,
      );
      const el = card.current;
      const mark = next && marker(next.owner, next.anchor);
      if (!el || !mark || !text) return;
      const m = mark.getBoundingClientRect();
      const h = el.offsetHeight;
      const y = Math.min(
        Math.max(m.top - 14, top + 10),
        box.bottom - h - 12,
      );
      el.style.left = Math.round(text.right + GAP) + "px";
      el.style.width = Math.round(Math.min(CARD_MAX, spare)) + "px";
      el.style.transform = `translateY(${Math.round(y)}px)`;
    };
    const redraw = () => {
      if (!frame) frame = requestAnimationFrame(place);
    };
    redrawRef.current = redraw;
    const resize = new ResizeObserver(redraw);
    resize.observe(paper);
    paper.addEventListener("scroll", redraw, { passive: true });
    window.addEventListener("resize", redraw);
    document.fonts.ready.then(redraw);
    place();
    return () => {
      cancelAnimationFrame(frame);
      resize.disconnect();
      paper.removeEventListener("scroll", redraw);
      window.removeEventListener("resize", redraw);
    };
  }, []);
  // A new pick, page or card height re-places the card, including after
  // Back/Forward, without a resize event that would clear a pointer preview.
  useLayoutEffect(() => {
    redrawRef.current();
  });

  useEffect(() => {
    if (dismissed && dismissed !== key) setDismissed(null);
  }, [dismissed, key]);

  // Fetch one expansion only once the reader settles on its mark.
  useEffect(() => {
    if (!key) return;
    const timer = window.setTimeout(() => setSettled(key), LEAD_DWELL);
    return () => clearTimeout(timer);
  }, [key]);

  const id = spot && pages[spot.owner]?.anchors[spot.anchor]?.expansions[0];
  const exp = id ? index.expansions.find((e) => e.id === id) : undefined;
  const shown = !!exp && dismissed !== key;
  const file = useFile<Page>(shown && settled === key ? exp?.file : undefined);
  const opening = useMemo(
    () => (file?.value ? lead(file.value.html) : ""),
    [file?.value],
  );
  const mark = spot && marker(spot.owner, spot.anchor);
  const tone = mark?.dataset.tone;

  // Hovering the card names the passage it belongs to.
  useEffect(() => {
    const el = card.current;
    const mark = spot && marker(spot.owner, spot.anchor);
    if (!el || !mark) return;
    const on = () => mark.setAttribute("data-margin-hover", "");
    const off = () => mark.removeAttribute("data-margin-hover");
    el.addEventListener("pointerenter", on);
    el.addEventListener("pointerleave", off);
    return () => {
      off();
      el.removeEventListener("pointerenter", on);
      el.removeEventListener("pointerleave", off);
    };
  }, [spot]);

  return (
    <aside
      ref={card}
      className="margin-detail"
      data-tone={tone}
      hidden={!shown}
      aria-label={exp ? "Margin detail: " + exp.title : undefined}
    >
      {exp && (
        <>
          <div className="margin-detail__head">
            <span className="small-heading">Expansion · {exp.kind}</span>
            <button
              type="button"
              className="iconbtn"
              aria-label="Hide this margin detail"
              title="Hide until the next detail"
              onClick={() => {
                setDismissed(key);
                mark?.focus({ preventScroll: true });
              }}
            >
              ×
            </button>
          </div>
          <p className="margin-detail__title">{exp.title}</p>
          {opening ? (
            <p
              className="margin-detail__lead"
              dangerouslySetInnerHTML={{ __html: opening }}
            />
          ) : null}
          <button
            type="button"
            className="margin-detail__open"
            onClick={() => onOpen(exp.id)}
          >
            Open expansion{" "}
            <span aria-hidden="true">→</span>
          </button>
        </>
      )}
    </aside>
  );
}
