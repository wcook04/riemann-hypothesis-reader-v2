// The header's help button and the question-mark shortcut share this session.

import { useSyncExternalStore } from "react";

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

function changeAddress(url: string) {
  const oldURL = window.location.href;
  const next = new URL(url, oldURL);
  if (next.origin !== location.origin || next.href === oldURL) return;
  history.replaceState(history.state, "", next.href);
  window.dispatchEvent(
    new HashChangeEvent("hashchange", { oldURL, newURL: next.href }),
  );
}

type Origin = {
  url: string;
  x: number;
  y: number;
  focus: HTMLElement | null;
  scopedScroll: { selector: string; top: number }[];
};
let origin: Origin | undefined;
export const tour = {
  running: () => state.running,
  navigate: changeAddress,

  start() {
    if (state.running) return;
    origin = {
      url: window.location.href,
      x: scrollX,
      y: scrollY,
      focus:
        document.activeElement instanceof HTMLElement
          ? document.activeElement
          : null,
      scopedScroll: [".toc", ".archive-index", ".lean-view__source"].flatMap(
        (selector) => {
          const el = document.querySelector<HTMLElement>(selector);
          return el ? [{ selector, top: el.scrollTop }] : [];
        },
      ),
    };
    set({ ...state, running: true });
  },
  /** Ended by Done, by Skip or by Escape: in each case the reader has seen what it is. */
  end() {
    try {
      localStorage.setItem(KEY, "1");
    } catch {
      /* Keep the tour usable when browser storage is unavailable. */
    }
    set({ running: false, done: true });
    const start = origin;
    origin = undefined;
    if (!start) return;
    changeAddress(start.url);
    // React may first remount a lazy view and then scroll its selected anchor into
    // place. Preserve the reader's actual position after that navigation settles.
    const restore = () => {
      if (state.running || location.href !== start.url) return;
      window.scrollTo({ left: start.x, top: start.y, behavior: "instant" });
      for (const { selector, top } of start.scopedScroll) {
        const el = document.querySelector<HTMLElement>(selector);
        if (el) el.scrollTop = top;
      }
      const focus = start.focus?.isConnected
        ? start.focus
        : Array.from(
            document.querySelectorAll<HTMLElement>('[data-tour="start"]'),
          ).find((el) => el.getBoundingClientRect().width);
      focus?.focus({ preventScroll: true });
    };
    requestAnimationFrame(() => requestAnimationFrame(restore));
    window.setTimeout(restore, 140);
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
