// Adapted from the paired essay reader's Tour.tsx: a moving subject ring,
// demonstration ripple, edge-aware card placement and a live page below them.
import {
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { createPortal } from "react-dom";
import { tour } from "./tourState";
import "./tour.css";

type Side = "below" | "above" | "left" | "right";
type Step = {
  at: string;
  target: () => HTMLElement | null;
  title: string;
  body: string;
  yours: ReactNode;
  show?: (el: HTMLElement) => void;
  sides: Side[];
};
function visible(selector: string) {
  return (
    Array.from(document.querySelectorAll<HTMLElement>(selector)).find(
      (el) =>
        el.getClientRects().length > 0 &&
        !el.closest("[hidden]") &&
        el.getBoundingClientRect().height > 0,
    ) || null
  );
}
function first(selector: string) {
  return () => visible(selector);
}
const read = "#/read/sec-landau";
const chosen = read + "?owner=sec-landau&anchor=at-02-n002&record=02-n002";
const passage = first(
  '[data-document="sec-landau"] button[data-anchor="at-02-n002"]',
);
const source = "#/read/sec-list?lean=riemannHypothesis&leanLine=5";
const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const steps: Step[] = [
  {
    at: read,
    target: passage,
    title: "Read a marked passage",
    body: "The mark beside Landau’s lemma opens an explanation and its comparison with Lean.",
    yours: "Select another mark in the paper.",
    sides: ["below", "above", "right"],
    show() {
      tour.navigate(chosen);
    },
  },
  {
    at: chosen,
    target: first('[data-reader-step="next"]'),
    title: "Step through marked passages",
    body: "The arrows move to the neighboring mark and open its evidence. Watch the selected passage change.",
    yours: (
      <>
        Use <kbd className="kbd">←</kbd> or <kbd className="kbd">→</kbd> to take
        another step.
      </>
    ),
    sides: ["below", "above", "left"],
    show(el) {
      el.click();
    },
  },
  {
    at: "#/read/sec-thmB?owner=sec-thmB&anchor=at-05-n017&record=05-n017",
    target: first('[data-record="05-n017"] details.question > summary'),
    title: "Open a further question",
    body: "At this step in Theorem B, a question asks why the codimension is multiplied by the number of translates. The answer opens beneath it.",
    yours: "Select the question to fold its answer away.",
    sides: ["left", "below", "above"],
    show(el) {
      if (!el.closest("details")?.open) el.click();
    },
  },
  {
    at: "#questions?section=sec-landau",
    target: () =>
      location.hash.includes("sign-is-needed")
        ? visible(".q-answer h2,.q-answer h3")
        : visible('.q-index a[href*="sign-is-needed"]'),
    title: "Find questions about a section",
    body: "The questions for Landau’s lemma include a worked example of what happens when the density changes sign.",
    yours:
      "Follow the passage link beneath the answer to see the question in context.",
    sides: ["right", "above", "below"],
    show() {
      const link = visible('.q-index a[href*="sign-is-needed"]');
      if (link) {
        tap(link);
        tour.navigate(link.getAttribute("href")!);
      }
    },
  },
  {
    at: "#map/argument/thm%3Acriterion",
    target: () => visible(".m-selected .m-diagram [data-map-focus]"),
    title: "Follow an argument on the map",
    body: "The center names the selected result. An input leads to Landau’s lemma and the results that use it.",
    yours: "Select a neighboring result to trace its connections.",
    sides: ["above", "below", "left", "right"],
    show() {
      const edge = visible(
        '.m-selected .m-node[href="#map/argument/lem%3Alandau"]',
      );
      if (edge) {
        tap(edge);
        tour.navigate(edge.getAttribute("href")!);
      }
    },
  },
  {
    at: source,
    target: first('dialog.lean-view [data-lean-note="note:rh-wrapper"]'),
    title: "Read the annotated Lean source",
    body: "The annotation explains how the exported Riemann hypothesis theorem reaches the definition in Mathlib. Its line number gives you an address for this exact source.",
    yours: "Select a line number to share that line.",
    sides: ["right", "above", "below", "left"],
    show() {
      const line = visible(
        'dialog.lean-view [data-lean-line="5"] .lean-view__line-number',
      );
      if (line) tap(line);
    },
  },
];
function tap(el: HTMLElement) {
  const box = el.getBoundingClientRect();
  if (reduced() || !box.width || !box.height) return;
  const mark = document.createElement("span");
  mark.className = "tour-tap";
  mark.setAttribute("aria-hidden", "true");
  mark.style.left = Math.round(box.left + Math.min(box.width / 2, 120)) + "px";
  mark.style.top = Math.round(box.top + box.height / 2) + "px";
  (el.closest("dialog[open]") || document.body).append(mark);
  setTimeout(() => mark.remove(), 850);
}
const EDGE = 12,
  GAP = 12;
function topEdge() {
  return (
    Math.max(0, visible(".masthead")?.getBoundingClientRect().bottom ?? 0) +
    EDGE
  );
}
function inView(box: DOMRect) {
  return box.top >= topEdge() && box.bottom <= window.innerHeight - EDGE;
}
function scrollToTarget(target: HTMLElement) {
  const b = target.getBoundingClientRect();
  if (!inView(b))
    target.scrollIntoView({
      block: "center",
      inline: "nearest",
      behavior: "instant",
    });
}
export default function Tour() {
  const [n, setN] = useState(0),
    [box, setBox] = useState<DOMRect | null>(null),
    [ready, setReady] = useState(false),
    [travelling, setTravelling] = useState(false);
  const [awaiting, setAwaiting] = useState(false),
    [host, setHost] = useState<Element>(document.body);
  const card = useRef<HTMLDivElement>(null);
  const step = steps[n];
  const end = () => tour.end();
  const move = (by: number) => {
    if (n + by >= steps.length) end();
    else if (n + by >= 0) setN(n + by);
  };
  useEffect(() => {
    tour.navigate(step.at);
    setReady(false);
    setAwaiting(false);
    let found = false;
    const timers: number[] = [];
    const late = window.setTimeout(() => {
      if (!found) setAwaiting(true);
    }, 1800);
    function seek() {
      const modal = document.querySelector("dialog[open].lean-view");
      setHost(modal ?? document.body);
      const el = step.target();
      if (!el) return;
      if (!found) {
        found = true;
        setAwaiting(false);
        scrollToTarget(el);
        setTravelling(true);
        timers.push(
          window.setTimeout(() => setTravelling(false), reduced() ? 0 : 480),
        );
        timers.push(
          window.setTimeout(() => setReady(true), reduced() ? 0 : 175),
        );
        timers.push(
          window.setTimeout(
            () => {
              const now = step.target();
              if (now) {
                tap(now);
                step.show?.(now);
              }
            },
            reduced() ? 100 : 680,
          ),
        );
      }
      const rect = el.getBoundingClientRect();
      setBox((last) =>
        last &&
        last.x === rect.x &&
        last.y === rect.y &&
        last.width === rect.width &&
        last.height === rect.height
          ? last
          : rect,
      );
    }
    seek();
    const refresh = window.setInterval(seek, 120);
    window.addEventListener("scroll", seek, true);
    window.addEventListener("resize", seek);
    return () => {
      window.clearInterval(refresh);
      window.clearTimeout(late);
      timers.forEach(window.clearTimeout);
      window.removeEventListener("scroll", seek, true);
      window.removeEventListener("resize", seek);
    };
  }, [n, step]);
  // The donor's placement solves each side in preferred order and clamps the
  // final rectangle inside the viewport, including phones with a short viewport.
  useLayoutEffect(() => {
    const el = card.current;
    if (!el || (!ready && !awaiting)) return;
    const w = el.offsetWidth,
      h = el.offsetHeight;
    const top = Math.min(topEdge(), Math.max(EDGE, innerHeight - h - EDGE));
    const clamp = (x: number, lo: number, hi: number) =>
      Math.max(lo, Math.min(x, Math.max(lo, hi)));
    const b = awaiting || !box ? new DOMRect(EDGE, top, 0, 0) : box;
    const x = clamp(b.left, EDGE, innerWidth - w - EDGE),
      y = clamp(b.top, top, innerHeight - h - EDGE);
    const options: Record<Side, { left: number; top: number } | false> = {
      below: b.bottom + GAP + h <= innerHeight - EDGE &&
        b.bottom >= 0 && { left: x, top: b.bottom + GAP },
      above: b.top - GAP - h >= top &&
        b.top <= innerHeight + h && { left: x, top: b.top - GAP - h },
      left: b.left - GAP - w >= EDGE && { left: b.left - GAP - w, top: y },
      right: b.right + GAP + w <= innerWidth - EDGE && {
        left: b.right + GAP,
        top: y,
      },
    };
    const side = step.sides.find((s) => options[s]);
    const pos = (side && options[side]) || {
      left: x,
      top: clamp(b.bottom - h - GAP, top, innerHeight - h - EDGE),
    };
    el.style.left =
      Math.round(clamp(pos.left, EDGE, innerWidth - w - EDGE)) + "px";
    el.style.top =
      Math.round(clamp(pos.top, top, innerHeight - h - EDGE)) + "px";
  }, [box, awaiting, ready, host, step]);
  useEffect(() => {
    if (ready || awaiting)
      card.current
        ?.querySelector<HTMLButtonElement>(".tour__next")
        ?.focus({ preventScroll: true });
  }, [n, ready, awaiting, host]);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        e.stopImmediatePropagation();
        end();
      }
    };
    window.addEventListener("keydown", key, true);
    return () => window.removeEventListener("keydown", key, true);
  }, []);
  const shown = ready || awaiting;
  return createPortal(
    <>
      {box && !awaiting && (
        <div
          aria-hidden="true"
          className="tour-ring"
          data-travel={travelling ? "" : undefined}
          style={{
            left: box.left - 5,
            top: box.top - 5,
            width: box.width + 10,
            height: box.height + 10,
          }}
        >
          <span key={n} className="tour-ring__pulse" />
        </div>
      )}
      <div
        ref={card}
        className="tour"
        data-tour-step={n + 1}
        role="dialog"
        aria-modal="false"
        aria-labelledby="tour-title"
        data-waiting={shown ? undefined : ""}
        inert={!shown}
      >
        <div
          className="tour__dots"
          role="img"
          aria-label={"Step " + (n + 1) + " of " + steps.length}
        >
          {steps.map((s, i) => (
            <span
              key={s.title}
              data-on={i === n ? "" : undefined}
              data-done={i < n ? "" : undefined}
            />
          ))}
        </div>
        <h2 id="tour-title" className="tour__title">
          {step.title}
        </h2>
        <div className="tour__body">
          <p>
            {awaiting
              ? "Waiting for this part of the reader to open."
              : step.body}
          </p>
        </div>
        {!awaiting && (
          <p className="tour__yours">
            <span className="tour__try">Try it</span> {step.yours}
          </p>
        )}
        <div className="tour__foot">
          <button type="button" className="tour__skip" onClick={end}>
            Skip tour
          </button>
          {n > 0 && (
            <button type="button" className="control" onClick={() => move(-1)}>
              Back
            </button>
          )}
          <button
            type="button"
            className="control tour__next"
            onClick={() => move(1)}
          >
            {n === steps.length - 1 ? "Done" : "Next"}
          </button>
        </div>
      </div>
    </>,
    host,
  );
}
