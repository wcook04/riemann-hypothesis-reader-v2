// Adapted from Frontier's ReadPage.tsx and Essay.tsx: pin > pointer preview >
// reading line. Only a pin goes into history. Keep a preview while the reader
// moves to the pane or opens one of its sources.
import { useEffect, useState, useRef } from "react";
import type { Page } from "../api";
import { visibleSection } from "./manuscript";
export type PassagePick = { owner: string; anchor: string };
const POINT_DWELL = 160,
  LEAVE_DWELL = 450;
function pick(el: Element | null): PassagePick | null {
  if (!el) return null;
  const mark = el.closest<HTMLElement>("[data-anchor],[data-topic-anchor]");
  const owner = mark?.closest<HTMLElement>("[data-document]")?.dataset.document;
  const anchor = mark?.dataset.anchor ?? mark?.dataset.topicAnchor;
  return owner && anchor ? { owner, anchor } : null;
}
function same(a: PassagePick | null, b: PassagePick | null) {
  return a?.owner === b?.owner && a?.anchor === b?.anchor;
}
export function useFollow(
  page?: Page,
  expPage?: Page,
  enabled = true,
  followReadingLine = true,
) {
  const [point, setPoint] = useState<PassagePick | null>(null);
  const [follow, setFollow] = useState<PassagePick | null>(null);
  const dwell = useRef(0);
  const ready = !!page;
  useEffect(() => {
    const root = document.getElementById("paper");
    if (!root || !ready || !enabled) return;
    let frame = 0;
    // Locate the last visible source marker at or above the family's reading line.
    function onLine() {
      frame = 0;
      if (!followReadingLine || !root?.offsetParent) return;
      const marks = Array.from(
        root.querySelectorAll<HTMLElement>("button.reader-anchor"),
      );
      const top =
        root.querySelector(".paper-tools")?.getBoundingClientRect().bottom ??
        root.getBoundingClientRect().top;
      const y = top + (innerHeight - top) * 0.3;
      let lo = 0,
        hi = marks.length - 1,
        found = -1;
      while (lo <= hi) {
        const mid = (lo + hi) >> 1;
        if (marks[mid].getBoundingClientRect().top <= y) {
          found = mid;
          lo = mid + 1;
        } else hi = mid - 1;
      }
      const mark = marks[found];
      const part = mark?.closest<HTMLElement>("[data-manuscript-part]");
      const current =
        mark && mark.getBoundingClientRect().bottom > top &&
        part?.dataset.manuscriptPart === visibleSection(root)
          ? pick(mark)
          : null;
      setFollow((previous) => (same(previous, current) ? previous : current));
    }
    function onScroll() {
      clearTimeout(dwell.current);
      setPoint(null);
      if (!frame) frame = requestAnimationFrame(onLine);
    }
    const over = (event: PointerEvent) => {
      if (event.pointerType === "touch") return;
      const el = event.target instanceof Element ? event.target : null;
      if (el?.closest(".right-rail,.margin-detail")) {
        clearTimeout(dwell.current);
        return;
      }
      const direct = pick(el);
      const block = el?.closest("p,li,blockquote");
      // Where the pointer is in the paragraph matters if it carries several notes.
      const candidates =
        block && root?.contains(block)
          ? Array.from(block.querySelectorAll<HTMLElement>(".reader-anchor"))
          : [];
      const hit = candidates.sort((a, b) => {
        const dist = (n: HTMLElement) => {
          const r = n.getBoundingClientRect();
          return (
            Math.abs(event.clientY - r.top) * 2 +
            Math.abs(event.clientX - r.left)
          );
        };
        return dist(a) - dist(b);
      })[0];
      const spot = direct ?? pick(hit ?? null);
      clearTimeout(dwell.current);
      dwell.current = window.setTimeout(
        () => setPoint((prev) => (same(prev, spot) ? prev : spot)),
        spot ? POINT_DWELL : LEAVE_DWELL,
      );
    };
    setPoint(null);
    onLine();
    root.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    document.addEventListener("pointerover", over, { passive: true });
    return () => {
      clearTimeout(dwell.current);
      cancelAnimationFrame(frame);
      root.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
      document.removeEventListener("pointerover", over);
    };
  }, [ready, expPage, enabled, followReadingLine]);
  return enabled ? (point ?? (followReadingLine ? follow : null)) : null;
}
