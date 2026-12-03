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
  prepare?: (el: HTMLElement) => void;
  show?: (el: HTMLElement) => void;
  sides: Side[];
};
// Prefer the active reader sheet on a phone. Its tab strip has the same IDs
// as the strip in the paper behind it.
function tourHost() {
  return (
    Array.from(document.querySelectorAll<HTMLDialogElement>("dialog[open]"))
      .filter((el) => el.getClientRects().length && !el.closest("[hidden]"))
      .at(-1) ?? document.body
  );
}
function visible(selector: string) {
  return (
    Array.from(tourHost().querySelectorAll<HTMLElement>(selector)).find(
      (el) =>
        el.getClientRects().length &&
        !el.closest("[hidden]") &&
        el.getBoundingClientRect().height > 0,
    ) ?? null
  );
}
const first = (selector: string) => () => visible(selector);
const read = "#/read/sec-list";
const chosen = read + "?owner=sec-list&anchor=at-01-t001&record=01-t001";
const context = chosen + "&pane=context";
const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const dockTab = (id: string) =>
  first('[role="tab"][data-dock-tab="' + id + '"]');
const paperScroll = first('[data-reader-scroll="paper"]');
const sides: Side[] = ["left", "below", "above", "right"];
const choose = (el: HTMLElement) => el.click();
let selectedNeighbour = "";
const steps: Step[] = [
  {
    at: read,
    target: paperScroll,
    title: "Scroll the paper",
    body: "Watch the introduction move inside its own pane. The tools above it stay in reach.",
    yours: "Scroll further into the introduction, or back to the abstract.",
    sides: ["right", "above", "below"],
    prepare(el) {
      el.scrollTo({ top: 0, behavior: "instant" });
    },
    show(el) {
      el.scrollTo({
        top: Math.round(el.clientHeight * 0.72),
        behavior: reduced() ? "instant" : "smooth",
      });
    },
  },
  {
    at: read,
    target: first('[data-document="sec-list"] math[data-topic-anchor="at-01-t001"]'),
    title: "Select a marked passage",
    body: "Select the Dirichlet nonvanishing formula to open its comparison with Lean. The selected passage stays in the paper.",
    yours: "Select a marked formula or underlined phrase.",
    sides,
    show(el) {
      el.dispatchEvent(new MouseEvent("click", { bubbles: true }));
      // Quiet reading removes pointer actions on coloured phrases.
      if (!location.hash.includes("at-01-t001"))
        visible('[data-document="sec-list"] button[data-anchor="at-01-t001"]')?.click();
    },
  },
  {
    at: chosen,
    target: first('[data-reader-step="next"]'),
    title: "Step to the next passage",
    body: "The right arrow moves the selection to the next marked passage and opens its evidence.",
    yours: (
      <>
        Use <kbd className="kbd">←</kbd> or <kbd className="kbd">→</kbd> to
        follow another passage.
      </>
    ),
    sides,
    show: choose,
  },
  {
    at: chosen,
    target: dockTab("context"),
    title: "Open 1 · Context",
    body: "Context brings the annotation, its Lean source and its local proof map into one pane.",
    yours: "Use the numbered tabs to keep the paper at the same passage.",
    sides,
    show: choose,
  },
  {
    at: context,
    target() {
      return (
        visible('.lean-view [data-lean-line].is-active') ??
        visible('.passage-dock:not([data-source-collapsed]) [data-inline-line].is-active') ??
        visible('[data-dock-layer="lean"] [data-open-lean]')
      );
    },
    title: "Read the Lean source",
    body: "The highlighted declaration identifies the formal result being compared with the paper. Open Lean source gives it a full window when the preview is short.",
    yours: "Read the cited line and its surrounding declarations.",
    sides,
    show(el) {
      const href = el.dataset.openLean !== undefined && el.getAttribute("href");
      if (href) tour.navigate(href);
    },
  },
  {
    at: context,
    target() {
      const graph = visible('[data-dock-layer="map"] .lg');
      if (!graph) return null;
      return (
        (selectedNeighbour &&
          graph.querySelector<HTMLElement>(
            '.lg__subject[data-claim="' + CSS.escape(selectedNeighbour) + '"]',
          )) ||
        graph.querySelector<HTMLElement>(
          ".lg__card[data-claim]:not(.lg__subject)",
        )
      );
    },
    title: "Follow a connection below the source",
    body: "Select a neighboring result to move it to the center. Its arrows now connect that result to its own inputs and consequences.",
    yours: "Choose another result to trace a different connection.",
    sides,
    prepare() {
      selectedNeighbour = "";
    },
    show(el) {
      selectedNeighbour = el.dataset.claim ?? "";
      el.click();
    },
  },
  {
    at: context,
    target: dockTab("map"),
    title: "Open 2 · Map",
    body: "The Map tab gives the proof diagram its own pane while the paper stays open.",
    yours: "Follow an arrow to a neighboring result.",
    sides,
    show: choose,
  },
  {
    at: chosen + "&pane=map",
    target: dockTab("sources"),
    title: "Open 3 · Sources",
    body: "Sources collects the references for this passage. The selected text stays in the paper while the pane changes.",
    yours: "Open a reference to inspect the cited source.",
    sides,
    show: choose,
  },
  {
    at: chosen + "&pane=sources",
    target: dockTab("compare"),
    title: "Open 4 · Compare",
    body: "Compare connects the selected passage to the other edition and its recorded comparison.",
    yours: "Follow an edition link to read the passage in context.",
    sides,
    show: choose,
  },
  {
    at: "#questions?section=sec-landau",
    target: () =>
      location.hash.includes("sign-is-needed")
        ? visible(".q-answer h2,.q-answer h3")
        : visible('.q-index a[href*="sign-is-needed"]'),
    title: "Read a question and its answer",
    body: "What does nonnegativity force at the convergence boundary? The answer works through two densities and links back to Landau’s lemma.",
    yours:
      "Follow the passage link under the answer, or choose another question.",
    sides,
    show(el) {
      const href = el.getAttribute("href");
      if (href) tour.navigate(href);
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
export default function Tour({ paused }: { paused: boolean }) {
  const [n, setN] = useState(0),
    [box, setBox] = useState<DOMRect | null>(null),
    [ready, setReady] = useState(false),
    [travelling, setTravelling] = useState(false);
  const [awaiting, setAwaiting] = useState(false),
    [host, setHost] = useState<Element>(document.body);
  const card = useRef<HTMLDivElement>(null);
  const searchOpen = useRef(paused);
  const wasPaused = useRef(paused);
  searchOpen.current = paused;
  const step = steps[n];
  const end = () => tour.end();
  const move = (by: number) => {
    if (n + by >= steps.length) end();
    else if (n + by >= 0) setN(n + by);
  };
  useEffect(() => {
    setReady(false);
    setAwaiting(false);
    let routed = false;
    let found = false;
    let late = 0;
    let example = 0;
    const timers: number[] = [];
    function demonstrate() {
      if (!tour.running()) return;
      if (searchOpen.current) {
        example = window.setTimeout(demonstrate, 120);
        return;
      }
      const target = step.target();
      if (target) {
        if (step.show && target !== paperScroll()) tap(target);
        step.show?.(target);
      }
    }
    function seek() {
      if (searchOpen.current || !tour.running()) return;
      if (!routed) {
        routed = true;
        tour.navigate(step.at);
        late = window.setTimeout(() => { if (!found) setAwaiting(true); }, 1800);
      }
      setHost(tourHost());
      const el = step.target();
      if (!el) return;
      if (!found) {
        found = true;
        setAwaiting(false);
        step.prepare?.(el);
        if (el !== paperScroll()) scrollToTarget(el);
        setTravelling(true);
        timers.push(
          window.setTimeout(() => setTravelling(false), reduced() ? 0 : 480),
        );
        timers.push(
          window.setTimeout(() => setReady(true), reduced() ? 0 : 175),
        );
        example = window.setTimeout(demonstrate, reduced() ? 100 : 680);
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
      window.clearTimeout(example);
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
    const resuming = wasPaused.current && !paused;
    wasPaused.current = paused;
    if (paused || (!ready && !awaiting)) return;
    // Search returns focus to its opener. If the control was hidden while
    // Search closed, the resumed step is the next keyboard destination.
    if (resuming && document.activeElement !== document.body) return;
    card.current
      ?.querySelector<HTMLButtonElement>(".tour__next")
      ?.focus({ preventScroll: true });
  }, [n, ready, awaiting, host, paused]);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape" && !searchOpen.current && !e.defaultPrevented) {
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
          hidden={paused}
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
        hidden={paused}
        data-waiting={shown ? undefined : ""}
        inert={paused || !shown}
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
