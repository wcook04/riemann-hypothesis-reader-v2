import { startTransition, useEffect, useState } from "react";
import { load, type Index, type Page, type Section } from "../api";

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
        });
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
        startTransition(() =>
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
// entry's two independent scrollports, including opaque browser Back/Forward.
type ReadingPlace = {
  hash: string;
  paper: number;
  dock: number;
  annotation: number;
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
  };
}
export function restoreReadingPlace(place: ReadingPlace) {
  let frame = 0,
    stopped = false;
  const started = performance.now();
  // Returning can remount the lazy annotation and reflow a preceding equation.
  // Keep the exact offset while those are laid out. Fresh input takes priority.
  function restore() {
    if (stopped || location.hash !== place.hash) return;
    const paper = document.getElementById("paper");
    if (!paper?.offsetParent) return;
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
    const elapsed = performance.now() - started;
    if (
      elapsed < 450 ||
      (place.annotation > 0 && !annotation && elapsed < 1800)
    )
      frame = requestAnimationFrame(restore);
  }
  const stop = () => {
    stopped = true;
    cancelAnimationFrame(frame);
  };
  for (const name of ["wheel", "touchmove", "pointerdown", "keydown"])
    document.addEventListener(name, stop, { passive: true, capture: true });
  frame = requestAnimationFrame(restore);
  return () => {
    stop();
    for (const name of ["wheel", "touchmove", "pointerdown", "keydown"])
      document.removeEventListener(name, stop, true);
  };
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
