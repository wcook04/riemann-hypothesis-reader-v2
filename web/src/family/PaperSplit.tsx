// Adapted from the Apache-licensed Proof Reader PaperSplit and Quartic ReaderSplit.
// The divider changes one CSS width while the paper and companion measure themselves.
// The same split applies whether or not the companion contains an expansion.
import { useLayoutEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";

const KEY = `rhv2-reader-paper-share:${import.meta.env.BASE_URL}`;
const MIN_PAPER = 705;
const MAX_PAPER = 1020;
const MIN_COMPANION = 340;

function bounds(available: number) {
  const max = Math.min(MAX_PAPER, available - MIN_COMPANION);
  const min = Math.min(MIN_PAPER, available * 0.59 - 22, max - 60);
  return { min: min / available, max: max / available };
}

function savedShare(key: string): number | null {
  try {
    const value = Number(localStorage.getItem(key));
    return value > 0.2 && value < 0.8 ? value : null;
  } catch {
    return null;
  }
}

export function PaperSplit() {
  const handle = useRef<HTMLDivElement>(null);
  const share = useRef<number | null>(null);
  const stopDrag = useRef<(() => void) | null>(null);
  const [percent, setPercent] = useState(50);
  const [limits, setLimits] = useState({ min: 25, max: 75 });

  function layout() {
    const grip = handle.current;
    const reader = grip?.closest<HTMLElement>(".reader");
    const paper = reader?.querySelector<HTMLElement>(":scope > .reader__paper");
    const companion = grip?.parentElement;
    if (!grip || !reader || !paper || !companion) return null;
    return { grip, reader, paper, companion };
  }

  function write(reader: HTMLElement, value: number | null, available: number) {
    const { min, max } = bounds(available);
    const next = value === null ? null : Math.min(max, Math.max(min, value));
    reader.toggleAttribute("data-paper-split", next !== null);
    if (next === null) reader.style.removeProperty("--reader-split-width");
    else reader.style.setProperty("--reader-split-width", `${Math.round(next * available)}px`);
    return next;
  }

  function save() {
    try {
      if (share.current === null) localStorage.removeItem(KEY);
      else localStorage.setItem(KEY, String(share.current));
    } catch {
      // The divider still works with storage disabled.
    }
  }

  function resize(delta?: number) {
    const elements = layout();
    if (!elements) return;
    const width = elements.paper.offsetWidth;
    const available = width + elements.companion.offsetWidth;
    if (!available) return;
    const requestedWidth = Number.parseFloat(elements.reader.style.getPropertyValue("--reader-split-width"));
    const current = (requestedWidth || width) / available;
    share.current = write(elements.reader, delta === undefined ? null : current + delta, available);
    save();
  }

  useLayoutEffect(() => {
    const elements = layout();
    if (!elements) return;
    const { reader, paper, companion } = elements;
    let capacity = paper.offsetWidth + companion.offsetWidth;
    share.current = savedShare(KEY);
    if (capacity && share.current !== null) write(reader, share.current, capacity);
    const measure = () => {
      const width = paper.offsetWidth + companion.offsetWidth;
      if (!width) return;
      if (width !== capacity) {
        capacity = width;
        // A tighter window can limit the CSS width without changing the saved share.
        if (share.current !== null) write(reader, share.current, width);
      }
      const limit = bounds(width);
      const min = Math.round(100 * limit.min);
      const max = Math.round(100 * limit.max);
      setLimits((previous) =>
        previous.min === min && previous.max === max ? previous : { min, max });
      setPercent(Math.round(100 * paper.offsetWidth / width));
    };
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(paper);
    observer.observe(companion);
    return () => {
      observer.disconnect();
      stopDrag.current?.();
      reader.removeAttribute("data-paper-split");
      reader.style.removeProperty("--reader-split-width");
    };
  }, []);

  function drag(event: PointerEvent<HTMLDivElement>) {
    const elements = layout();
    if (event.button !== 0 || !elements) return;
    const { grip, reader, paper, companion } = elements;
    const available = paper.offsetWidth + companion.offsetWidth;
    if (!available) return;
    event.preventDefault();
    grip.focus({ preventScroll: true });
    grip.setPointerCapture(event.pointerId);
    reader.classList.add("reader--resizing");
    const start = event.clientX;
    const initial = paper.offsetWidth;
    let x = start;
    let frame = 0;
    let moved = false;
    const draw = () => {
      frame = 0;
      if (moved) share.current = write(reader, (initial + x - start) / available, available);
    };
    const move = (next: globalThis.PointerEvent) => {
      x = next.clientX;
      moved ||= Math.abs(x - start) > 1;
      if (!frame) frame = requestAnimationFrame(draw);
    };
    const end = () => {
      if (frame) cancelAnimationFrame(frame);
      draw();
      grip.removeEventListener("pointermove", move);
      grip.removeEventListener("pointerup", end);
      grip.removeEventListener("pointercancel", end);
      grip.removeEventListener("lostpointercapture", end);
      reader.classList.remove("reader--resizing");
      stopDrag.current = null;
      if (moved) save();
    };
    grip.addEventListener("pointermove", move);
    grip.addEventListener("pointerup", end);
    grip.addEventListener("pointercancel", end);
    grip.addEventListener("lostpointercapture", end);
    stopDrag.current = end;
  }

  function key(event: KeyboardEvent<HTMLDivElement>) {
    const { key } = event;
    if (!["ArrowLeft", "ArrowRight", "Home", "Enter"].includes(key)) return;
    event.preventDefault();
    event.stopPropagation();
    if (key === "Home" || key === "Enter") resize();
    else resize(key === "ArrowRight" ? 0.025 : -0.025);
  }

  return (
    <div ref={handle} className="reader__split" role="separator" tabIndex={0}
      aria-orientation="vertical" aria-label="Resize paper and companion panes"
      aria-valuemin={limits.min} aria-valuemax={limits.max} aria-valuenow={percent}
      aria-valuetext={`Paper ${percent}%`}
      title="Drag to resize. Use arrow keys to adjust or double-click to reset."
      onPointerDown={drag} onKeyDown={key} onDoubleClick={() => resize()}>
      <span aria-hidden="true" />
    </div>
  );
}
