import { startTransition, useEffect, useState } from "react";
import { flushSync } from "react-dom";
import { load, type Index, type Page, type Section } from "../api";
import { readRoute } from "../navigation";

type Manuscript = {
  pages: Record<string, Page>;
  errors: Record<string, string>;
};

function readSections(sections: Section[]): Promise<Manuscript> {
  return Promise.allSettled(sections.map(({ file }) => load<Page>(file))).then(
    (results) => {
      const pages: Manuscript["pages"] = {},
        errors: Manuscript["errors"] = {};
      for (const [position, result] of results.entries()) {
        const { id } = sections[position];
        if (result.status === "fulfilled") pages[id] = result.value;
        else errors[id] = String(result.reason?.message ?? result.reason);
      }
      return { pages, errors };
    },
  );
}

const pendingRetentions = new WeakMap<HTMLElement, () => void>();
const restoringReadingPlaces = new WeakSet<HTMLElement>();

export function retainingManuscriptPlace(paper: HTMLElement) {
  return pendingRetentions.has(paper) || restoringReadingPlaces.has(paper);
}

function insertWithoutMovingReader(
  index: Index,
  arriving: Manuscript,
  update: () => void,
) {
  const paper = document.getElementById("paper");
  if (!paper?.offsetParent) {
    startTransition(update);
    return;
  }
  // A reference or deep link can be visible below the reading line while
  // the previous section still crosses it. Use the visible target itself.
  const hash = location.hash;
  const route = readRoute(hash);
  const owner = route.owner ?? route.expansion ?? route.section;
  const root = paper.querySelector(
    '[data-document="' + CSS.escape(owner) + '"]',
  );
  const addressedMark = route.label
    ? (root?.querySelector("#" + CSS.escape("loc-" + route.label)) ??
      root?.querySelector("#" + CSS.escape(route.label)))
    : route.anchor
      ? root?.querySelector(
          'button[data-anchor="' + CSS.escape(route.anchor) + '"]',
        )
      : undefined;
  const reference =
    paper.querySelector<HTMLElement>('a[data-label][aria-expanded="true"]') ??
    document.activeElement?.closest<HTMLElement>("a[data-label]");
  const bounds = paper.getBoundingClientRect();
  const mark = [reference, addressedMark].find((candidate) => {
    if (!candidate || !paper.contains(candidate)) return false;
    const top = candidate.getBoundingClientRect().top;
    return top >= bounds.top && top < bounds.bottom;
  });
  const visible =
    mark?.closest<HTMLElement>("[data-manuscript-part]")?.dataset.manuscriptPart ??
    visibleSection(paper);
  const preceding = index.sections.findIndex((section) => section.id === visible);
  const anchor =
    mark ??
    paper.querySelector<HTMLElement>(
      '[data-manuscript-part="' + CSS.escape(visible ?? "") + '"]',
    );
  const fillsGap = index.sections
    .slice(0, Math.max(0, preceding))
    .some(
      ({ id }) =>
        (arriving.pages[id] || arriving.errors[id]) &&
        !paper.querySelector('[data-document="' + CSS.escape(id) + '"]'),
    );
  if (!anchor || !fillsGap) {
    startTransition(update);
    return;
  }
  pendingRetentions.get(paper)?.();
  const retained = anchor;
  const top = retained.getBoundingClientRect().top;
  const previous = paper.style.overflowAnchor;
  paper.style.overflowAnchor = "none";
  flushSync(update);
  const started = performance.now();
  let frame = 0;
  let stableFrames = 0;
  const events = ["wheel", "touchmove", "pointerdown", "keydown"];
  function finish() {
    cancelAnimationFrame(frame);
    pendingRetentions.delete(paper!);
    paper!.style.overflowAnchor = previous;
    for (const name of events) paper!.removeEventListener(name, finish);
  }
  function retain() {
    if (location.hash !== hash || !retained.isConnected) return finish();
    const shift = retained.getBoundingClientRect().top - top;
    const moved = Math.abs(shift) > 1;
    if (moved) paper!.scrollTop += shift;
    // Late typesetting can run on the frame after fonts finish. Keep the
    // position through that pass as well, including when a frame ran late.
    const elapsed = performance.now() - started;
    const settled = elapsed >= 450 && !moved && document.fonts.status === "loaded";
    stableFrames = settled ? stableFrames + 1 : 0;
    if (elapsed < 1800 && stableFrames < 3)
      frame = requestAnimationFrame(retain);
    else finish();
  }
  pendingRetentions.set(paper, finish);
  for (const name of events)
    paper.addEventListener(name, finish, { passive: true });
  retain();
}

export function useManuscript(index: Index, current: string, enabled: boolean) {
  const [state, setState] = useState<Manuscript>({ pages: {}, errors: {} });
  const [started, setStarted] = useState(false);
  const first = index.sections[0]?.id;
  const priority =
    current === first ? (index.sections[1]?.id ?? current) : current;
  const ready = !!(state.pages[priority] || state.errors[priority]);

  useEffect(() => {
    if (!enabled) return;
    let active = true;
    // Keep the title, introduction and requested destination available before
    // downloading the rest. The cache shares these requests with cross-references.
    const sections = index.sections.filter(
      (item, position) => position < 2 || item.id === current,
    );
    // Commit each as it arrives. A slow introduction cannot block a deep link.
    for (const section of sections) {
      void readSections([section]).then((result) => {
        if (!active) return;
        insertWithoutMovingReader(index, result, () =>
          setState((before) => {
            const id = section.id;
            if (
              before.pages[id] === result.pages[id] &&
              before.errors[id] === result.errors[id]
            )
              return before;
            return {
              pages: { ...before.pages, ...result.pages },
              errors: { ...before.errors, ...result.errors },
            };
          }),
        );
      });
    }
    return () => {
      active = false;
    };
  }, [index, current, enabled]);

  useEffect(() => {
    if (!enabled || !ready || started) return;
    // Allow a browser paint before requesting and rendering the continuous tail.
    let second = 0;
    const first = requestAnimationFrame(() => {
      second = requestAnimationFrame(() => setStarted(true));
    });
    return () => {
      cancelAnimationFrame(first);
      cancelAnimationFrame(second);
    };
  }, [enabled, ready, started]);

  useEffect(() => {
    if (!started) return;
    let active = true;
    void readSections(index.sections.slice(2)).then((result) => {
      if (active)
        insertWithoutMovingReader(index, result, () =>
          setState((before) => ({
            pages: { ...result.pages, ...before.pages },
            errors: { ...result.errors, ...before.errors },
          })),
        );
    });
    return () => {
      active = false;
    };
  }, [index, started]);

  return state;
}
export function readingOffset() {
  return document.getElementById("paper")?.scrollTop ?? 0;
}
export function visibleSection(paper: HTMLElement) {
  const toolbarBottom =
    paper.querySelector(".paper-tools")?.getBoundingClientRect().bottom ??
    paper.getBoundingClientRect().top;
  const top =
    toolbarBottom +
    (paper.getBoundingClientRect().bottom - toolbarBottom) * 0.3;
  const parts = Array.from(
    paper.querySelectorAll<HTMLElement>("[data-manuscript-part]"),
  );
  return (
    parts
      .slice()
      .reverse()
      .find((el) => el.getBoundingClientRect().top <= top)?.dataset
      .manuscriptPart ?? parts[0]?.dataset.manuscriptPart
  );
}
export function visitSection(id: string) {
  const paper = document.getElementById("paper");
  if (!paper) return;
  if (id === "front") {
    paper.scrollTop = 0;
    return;
  }
  const heading = paper.querySelector<HTMLElement>(
    '[data-manuscript-part="' + CSS.escape(id) + '"]',
  );
  if (!heading) return;
  const height =
    paper.querySelector(".paper-tools")?.getBoundingClientRect().height ?? 0;
  paper.scrollTo({
    top:
      paper.scrollTop +
      heading.getBoundingClientRect().top -
      paper.getBoundingClientRect().top -
      height -
      12,
    behavior: "instant",
  });
}

// Fragment navigation keeps the document itself mounted. Remember each history
// entry's independent scrollports, including opaque browser Back/Forward.
type ReadingPlace = {
  hash: string;
  paper: number;
  dock: number;
  annotation: number;
  expansion?: number;
};
export function captureReadingPlace(hash = location.hash): ReadingPlace {
  const dock = document.querySelector<HTMLElement>("[data-reader-scroll=dock]");
  const annotation = (
    dock ?? document.getElementById("paper")
  )?.querySelector<HTMLElement>(".inline-lean__source");
  return {
    hash,
    paper: readingOffset(),
    dock: dock?.scrollTop ?? 0,
    annotation: annotation?.scrollTop ?? 0,
    expansion: document.querySelector("[data-reader-scroll=expansion]")?.scrollTop ?? 0,
  };
}
export function restoreReadingPlace(place: ReadingPlace) {
  const paper = document.getElementById("paper");
  if (!paper?.offsetParent) return;
  let frame = 0;
  const events = ["wheel", "touchmove", "pointerdown", "keydown"];
  restoringReadingPlaces.add(paper);
  const started = performance.now();
  const expansionTop = place.expansion ?? 0;
  // Returning can remount the lazy annotation and reflow a preceding equation.
  // Keep the exact offset while those are laid out. Fresh input takes priority.
  function restore() {
    if (location.hash !== place.hash || !paper?.offsetParent) return stop();
    const dock = document.querySelector<HTMLElement>(
      "[data-reader-scroll=dock]",
    );
    const annotation = (dock ?? paper).querySelector<HTMLElement>(
      ".inline-lean__source",
    );
    if (Math.abs(paper.scrollTop - place.paper) > 1)
      paper.scrollTop = place.paper;
    if (dock && Math.abs(dock.scrollTop - place.dock) > 1)
      dock.scrollTop = place.dock;
    if (
      annotation &&
      Number.isFinite(place.annotation) &&
      Math.abs(annotation.scrollTop - place.annotation) > 1
    )
      annotation.scrollTop = place.annotation;
    const expansion = document.querySelector<HTMLElement>(
      "[data-reader-scroll=expansion]",
    );
    if (expansion && Math.abs(expansion.scrollTop - expansionTop) > 1)
      expansion.scrollTop = expansionTop;
    const elapsed = performance.now() - started;
    if (
      elapsed < 450 ||
      (elapsed < 1800 &&
        ((place.annotation > 0 && !annotation) || (expansionTop > 0 && !expansion)))
    )
      frame = requestAnimationFrame(restore);
    else stop();
  }
  const stop = () => {
    cancelAnimationFrame(frame);
    restoringReadingPlaces.delete(paper);
    for (const name of events)
      document.removeEventListener(name, stop, true);
  };
  for (const name of events)
    document.addEventListener(name, stop, { passive: true, capture: true });
  restore();
  return stop;
}
export function savedReadingPlace(): ReadingPlace | undefined {
  const place = history.state?.rhReading;
  return place?.hash === location.hash && Number.isFinite(place.paper)
    ? place
    : undefined;
}
export function useReadingHistory(ready: boolean) {
  useEffect(() => {
    const paper = document.getElementById("paper");
    if (!ready || !paper) return;
    let timer = 0;
    function save() {
      if (
        !paper?.offsetParent ||
        (location.hash && !location.hash.startsWith("#/read/"))
      )
        return;
      const place = captureReadingPlace();
      history.replaceState({ ...history.state, rhReading: place }, "");
    }
    function schedule(event: Event) {
      const target = event.target;
      if (
        !(target instanceof HTMLElement) ||
        (target !== paper &&
          target.dataset.readerScroll !== "dock" &&
          target.dataset.readerScroll !== "expansion" &&
          !target.classList.contains("inline-lean__source"))
      )
        return;
      window.clearTimeout(timer);
      const at = location.hash;
      timer = window.setTimeout(() => {
        if (location.hash === at) save();
      }, 120);
    }
    // Save synchronously before a link or keyboard command creates a new entry.
    document.addEventListener("pointerdown", save, true);
    document.addEventListener("keydown", save, true);
    document.addEventListener("scroll", schedule, true);
    return () => {
      clearTimeout(timer);
      document.removeEventListener("pointerdown", save, true);
      document.removeEventListener("keydown", save, true);
      document.removeEventListener("scroll", schedule, true);
    };
  }, [ready]);
}
