// The header's help button and the question-mark shortcut share this session.

import { useSyncExternalStore } from "react";
import { captureReadingPlace } from "../family/manuscript";

const KEY = "rh-v2-tour-1";

const seen = (): boolean => {
  try {
    return localStorage.getItem(KEY) === "1";
  } catch {
    return false;
  }
};

let state = { running: false, done: seen() };
const listeners = new Set<() => void>();
const set = (next: typeof state) => {
  state = next;
  for (const listener of listeners) listener();
};

function announceAddress(oldURL: string) {
  if (oldURL !== location.href)
    window.dispatchEvent(new HashChangeEvent("hashchange", { oldURL, newURL: location.href }));
}

function changeAddress(url: string) {
  const oldURL = window.location.href;
  const next = new URL(url, oldURL);
  if (next.origin !== location.origin || next.href === oldURL) return;
  history.replaceState(history.state, "", next.href);
  announceAddress(oldURL);
}

const scrollHosts = [
  '[data-reader-scroll="paper"]',
  '[data-reader-scroll="dock"]',
  ".inline-lean__source",
  ".toc",
  ".archive-index",
  ".lean-view__source",
];

function displayed(selector: string) {
  const nodes = Array.from(
    document.querySelectorAll<HTMLElement>(selector),
  ).filter((el) => el.getClientRects().length);
  return nodes.find((el) => el.closest("dialog[open]")) ?? nodes[0];
}

// Stable selectors restore a focused control even if its section had to remount.
// Semantic identifiers take precedence over the position within a button group.
function focusPath(element: HTMLElement | null): string | undefined {
  if (!element) return;
  const parts: string[] = [];
  for (
    let el: HTMLElement | null = element;
    el && el !== document.body;
    el = el.parentElement
  ) {
    const key = [
      "data-dock-tab",
      "data-tour",
      "data-anchor",
      "data-lean-line",
      "data-record",
      "href",
      "aria-label",
    ].find((a) => el!.hasAttribute(a));
    if (key) {
      parts.unshift(
        el.localName +
          "[" +
          key +
          '="' +
          CSS.escape(el.getAttribute(key)!) +
          '"]',
      );
      break;
    }
    if (el.id) {
      parts.unshift("#" + CSS.escape(el.id));
      break;
    }
    const parent = el.parentElement;
    if (!parent) break;
    const others = Array.from(parent.children).filter(
      (child) => child.localName === el!.localName,
    );
    parts.unshift(
      el.localName + ":nth-of-type(" + (others.indexOf(el) + 1) + ")",
    );
  }
  return parts.join(" > ") || undefined;
}

type Origin = {
  url: string;
  historyState: unknown;
  place: ReturnType<typeof captureReadingPlace>;
  x: number;
  y: number;
  focus: HTMLElement | null;
  focusPath?: string;
  scopedScroll: { selector: string; top: number; left: number }[];
};
let origin: Origin | undefined;

function finish() {
  try {
    localStorage.setItem(KEY, "1");
  } catch {
    /* Keep the tour usable when browser storage is unavailable. */
  }
  const start = origin;
  origin = undefined;
  set({ running: false, done: true });
  return start;
}

export const tour = {
  running: () => state.running,
  navigate: changeAddress,
  readingHash: () => origin ? new URL(origin.url).hash : location.hash,

  follow(hash: string) {
    const oldURL = location.href;
    const start = state.running ? finish() : undefined;
    // Tour steps reuse the origin entry. Put it back before the deliberate
    // navigation so Back returns to the reader's passage, with its scroll.
    if (start) history.replaceState(start.historyState, "", start.url);
    if (location.hash === hash) {
      announceAddress(oldURL);
      return;
    }
    location.hash = hash;
    return start?.place;
  },

  start() {
    if (state.running) return;
    const focus =
      document.activeElement instanceof HTMLElement
        ? document.activeElement
        : null;
    const place = captureReadingPlace();
    origin = {
      url: window.location.href,
      historyState: { ...history.state, rhReading: place },
      place,
      x: scrollX,
      y: scrollY,
      focus,
      focusPath: focusPath(focus),
      scopedScroll: scrollHosts.flatMap((selector) => {
        const el = displayed(selector);
        return el ? [{ selector, top: el.scrollTop, left: el.scrollLeft }] : [];
      }),
    };
    set({ ...state, running: true });
  },
  /** Ended by Done, by Skip or by Escape: in each case the reader has seen what it is. */
  end() {
    const start = finish();
    if (!start) return;
    changeAddress(start.url);
    // Route effects may scroll to an anchor before its lazy source or diagram
    // finishes. Keep both original positions during that short reconstruction.
    const deadline = performance.now() + 2200;
    let stableSince = 0;
    let frame = 0;
    const stop = () => {
      cancelAnimationFrame(frame);
      for (const type of ["pointerdown", "keydown", "wheel", "touchstart"]) {
        window.removeEventListener(type, stop, true);
      }
    };
    for (const type of ["pointerdown", "keydown", "wheel", "touchstart"]) {
      window.addEventListener(type, stop, { capture: true, passive: true });
    }
    const restore = () => {
      if (state.running || location.href !== start.url) {
        stop();
        return;
      }
      let settled = true;
      if (scrollX !== start.x || scrollY !== start.y) {
        window.scrollTo({ left: start.x, top: start.y, behavior: "instant" });
        settled = false;
      }
      for (const { selector, top, left } of start.scopedScroll) {
        const el = displayed(selector);
        if (!el) {
          settled = false;
          continue;
        }
        if (
          Math.abs(el.scrollTop - top) > 1 ||
          Math.abs(el.scrollLeft - left) > 1
        ) {
          el.scrollTo({ top, left, behavior: "instant" });
          settled = false;
        }
      }
      const focus = start.focus?.isConnected
        ? start.focus
        : start.focusPath && displayed(start.focusPath);
      if (
        focus &&
        focus !== document.body &&
        document.activeElement !== focus
      ) {
        focus.focus({ preventScroll: true });
        settled = false;
      } else if (start.focusPath && !focus) {
        settled = false;
      }
      const now = performance.now();
      if (!settled || !stableSince) stableSince = now;
      if (now < deadline && now - stableSince < 240)
        frame = requestAnimationFrame(restore);
      else stop();
    };
    frame = requestAnimationFrame(restore);
  },
};

export function useTour(): { running: boolean; done: boolean } {
  return useSyncExternalStore(
    (listener) => {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
    () => state,
  );
}
