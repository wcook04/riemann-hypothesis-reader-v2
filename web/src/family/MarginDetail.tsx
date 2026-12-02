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
  // A new mark must hold the reading line this long before the card changes
  // to it, so a flick or a reversal keeps one title instead of cycling.
  SETTLE = 180,
  // The card already waited out SETTLE; fetch its opening soon after.
  LEAD_DWELL = 140;

type Pages = Record<string, Page | undefined>;
type Spot = { owner: string; anchor: string };
const same = (a: Spot | null, b: Spot | null) =>
  a?.owner === b?.owner && a?.anchor === b?.anchor;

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
  if (pick && pages[pick.owner]?.anchors[pick.anchor]?.expansions.length) {
    const mark = marker(pick.owner, pick.anchor)?.getBoundingClientRect();
    if (mark && mark.height && mark.top >= top && mark.bottom <= bottom)
      return pick;
  }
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
    const r = mark.getBoundingClientRect();
    if (!r.height || r.bottom < top + 8 || r.top > bottom - 40) continue;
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
  // of mark or of margin room re-renders. The card holds one place in the
  // margin at the reading line, as Frontier's fixed caption does, so it never
  // rides its mark up the page; the mark's underline names its passage.
  useLayoutEffect(() => {
    const paper = document.getElementById("paper");
    if (!paper) return;
    let frame = 0,
      timer = 0,
      scrolled = -Infinity,
      shownSpot: Spot | null = null,
      pending: Spot | null | undefined,
      since = 0;
    const place = () => {
      frame = 0;
      const now = performance.now();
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
      const el = card.current;
      const next = fits
        ? nearestDetail(paper, pages, pick, pinned, top, box.bottom)
        : null;
      // Keep the displayed destination while its controls are being used.
      const held = !!el && !el.hidden &&
        (el.contains(document.activeElement) || el.matches(":hover"));
      if (!fits) {
        shownSpot = null;
        pending = undefined;
      } else if (same(next, shownSpot) || held) pending = undefined;
      else if (pinned || now - scrolled > SETTLE) {
        // A pin, a pointer preview or a settled page changes at once.
        shownSpot = next;
        pending = undefined;
      } else {
        if (pending === undefined || !same(next, pending)) {
          pending = next;
          since = now;
        }
        if (now - since >= SETTLE) {
          shownSpot = pending;
          pending = undefined;
        } else {
          clearTimeout(timer);
          timer = window.setTimeout(redraw, since + SETTLE - now + 8);
        }
      }
      const committed = shownSpot;
      setSpot((prev) => (same(prev, committed) ? prev : committed));
      if (!el || !text) return;
      // While a change waits, a card whose mark has left the page fades.
      const mark = committed && marker(committed.owner, committed.anchor);
      const m = mark?.getBoundingClientRect();
      const away = !!committed && pending !== undefined &&
        (!m?.height || m.bottom < top || m.top > box.bottom);
      el.toggleAttribute("data-stale", away);
      // Reserve the card's full height so late text never moves it.
      const room = Math.min(innerHeight * 0.46, 420);
      const line = top + (box.bottom - top) * 0.3;
      const y = Math.max(Math.min(line - 14, box.bottom - room - 12), top + 10);
      el.style.left = Math.round(text.right + GAP) + "px";
      el.style.width = Math.round(Math.min(CARD_MAX, spare)) + "px";
      el.style.transform = `translateY(${Math.round(y)}px)`;
    };
    const redraw = () => {
      if (!frame) frame = requestAnimationFrame(place);
    };
    const scroll = () => {
      scrolled = performance.now();
      redraw();
      clearTimeout(timer);
      timer = window.setTimeout(redraw, SETTLE + 8);
    };
    redrawRef.current = redraw;
    const resize = new ResizeObserver(redraw);
    resize.observe(paper);
    paper.addEventListener("scroll", scroll, { passive: true });
    window.addEventListener("resize", redraw);
    const panel = card.current;
    panel?.addEventListener("focusout", redraw);
    panel?.addEventListener("pointerleave", redraw);
    document.fonts.ready.then(redraw);
    place();
    return () => {
      cancelAnimationFrame(frame);
      clearTimeout(timer);
      resize.disconnect();
      paper.removeEventListener("scroll", scroll);
      window.removeEventListener("resize", redraw);
      panel?.removeEventListener("focusout", redraw);
      panel?.removeEventListener("pointerleave", redraw);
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
          <p className="margin-detail__title" title={exp.title}>{exp.title}</p>
          <p
            className="margin-detail__lead"
            aria-hidden={!opening || undefined}
            dangerouslySetInnerHTML={{ __html: opening }}
          />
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
