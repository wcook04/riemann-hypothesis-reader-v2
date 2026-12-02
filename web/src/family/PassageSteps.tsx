// The Library paper toolbar steps through links in manuscript order. Only
// visible marks take part; opening a proof inserts its own links in place.
import { useEffect } from "react";
import { marker } from "../Paper";
import { readRoute } from "../navigation";
import type { PassagePick } from "./useFollow";
type Props = {
  current?: PassagePick | null;
  count: number;
  onPick(pick: PassagePick): void;
  disabled?: boolean;
};
export function PassageSteps({ current, count, onPick, disabled }: Props) {
  function step(direction: number) {
    const paper = document.getElementById("paper");
    if (disabled || !paper?.offsetParent) return;
    const marks = Array.from(
      paper.querySelectorAll<HTMLElement>("button.reader-anchor"),
    ).filter((el) => el.getClientRects().length);
    if (!marks.length) return;
    // A second keypress can arrive before React has rendered the previous hash.
    const route = readRoute(window.location.hash);
    const selection = route.anchor
      ? { owner: route.owner ?? route.section, anchor: route.anchor }
      : current;
    const selected = selection
      ? marker(selection.owner, selection.anchor)
      : null;
    const index = selected ? marks.indexOf(selected) : -1;
    const rank =
      index < 0
        ? direction > 0
          ? 0
          : marks.length - 1
        : (index + direction + marks.length) % marks.length;
    const el = marks[rank];
    onPick({
      owner: el.closest<HTMLElement>("[data-document]")!.dataset.document!,
      anchor: el.dataset.anchor!,
    });
  }
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (
        disabled ||
        e.defaultPrevented ||
        document.querySelector("dialog[open]") ||
        e.altKey ||
        e.ctrlKey ||
        e.metaKey ||
        e.shiftKey
      )
        return;
      if (
        e.target instanceof Element &&
        !e.target.closest(".passage-steps,button.reader-anchor") &&
        e.target.closest(
          "input,textarea,select,button,a,summary,[contenteditable],[role=separator],[role=slider],[role=tablist],.wide-formula,.m-diagram,.lg,.map-canvas",
        )
      )
        return;
      if (
        ["ArrowLeft", "ArrowRight", "j", "k"].includes(e.key) &&
        document.getElementById("paper")?.offsetParent
      ) {
        e.preventDefault();
        step(e.key === "ArrowRight" || e.key === "j" ? 1 : -1);
      }
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });
  return (
    <div
      className="passage-steps"
      role="group"
      aria-label="Step through marked passages"
    >
      <button
        disabled={disabled || !count}
        data-reader-step="prev"
        onClick={() => step(-1)}
        aria-label="Previous marked passage"
        title="Previous marked passage (←)"
      >
        ‹
      </button>
      <span aria-hidden="true">{count} links</span>
      <button
        disabled={disabled || !count}
        data-reader-step="next"
        onClick={() => step(1)}
        aria-label="Next marked passage"
        title="Next marked passage (→)"
      >
        ›
      </button>
    </div>
  );
}
