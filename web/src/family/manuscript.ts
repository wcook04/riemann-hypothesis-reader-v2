import { useEffect, useState } from "react";
import { load, type Index, type Page } from "../api";

// Fetch each independently addressable section once. Commit the adjacent sections
// together so a late earlier section cannot move a deep link after it has landed.
export function useManuscript(index: Index) {
  const [state, setState] = useState<{
    pages: Record<string, Page>;
    errors: Record<string, string>;
  }>();
  useEffect(() => {
    let active = true;
    Promise.allSettled(
      index.sections.map((section) => load<Page>(section.file)),
    ).then((results) => {
      if (!active) return;
      const pages: Record<string, Page> = {},
        errors: Record<string, string> = {};
      results.forEach((item, n) => {
        const id = index.sections[n].id;
        if (item.status === "fulfilled") pages[id] = item.value;
        else errors[id] = String(item.reason?.message ?? item.reason);
      });
      setState({ pages, errors });
    });
    return () => {
      active = false;
    };
  }, [index]);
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
  )?.querySelector<HTMLElement>(".dock-reading");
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
      ".dock-reading",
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
          !target.classList.contains("dock-reading"))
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
