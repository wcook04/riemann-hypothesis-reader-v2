// A click on a visible paper mark can briefly highlight its matching Context heading.

const DURATION = 160;
const RAPID = 600;
const FRESH = 1200;
type Capture = { id: string; at: number };

let captured: Capture | undefined;
let lastClick = -Infinity;
let cancelCurrent: (() => void) | undefined;

function reducedMotion() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

// Hit-test the visible part, including scroll containers and covering sheets.
// A positive client rectangle alone can belong to a clipped or covered row.
function visible(element: HTMLElement, rect: DOMRect) {
  const left = Math.max(rect.left, 0),
    right = Math.min(rect.right, innerWidth);
  const top = Math.max(rect.top, 0),
    bottom = Math.min(rect.bottom, innerHeight);
  return (
    left < right &&
    top < bottom &&
    element.contains(
      document.elementFromPoint((left + right) / 2, (top + bottom) / 2),
    )
  );
}

export function captureSelection(source: HTMLElement, id: string) {
  cancelCurrent?.();
  captured = undefined;
  const now = performance.now();
  const rapid = now - lastClick < RAPID;
  lastClick = now;
  if (rapid || reducedMotion() || document.querySelector("dialog[open]"))
    return;
  if (visible(source, source.getBoundingClientRect())) captured = { id, at: now };
}

/** Fade the heading in place and leave keyboard focus on the manuscript. */
export function landSelection(id: string, target: HTMLElement | null) {
  const from = captured;
  if (!target || from?.id !== id || performance.now() - from.at >= FRESH)
    return;
  const to = target.getBoundingClientRect();
  if (
    reducedMotion() ||
    document.querySelector("dialog[open]") ||
    typeof target.animate !== "function" ||
    !visible(target, to)
  )
    return;
  captured = undefined;
  const animation = target.animate(
    [{ opacity: 0.65 }, { opacity: 1 }],
    { id: "passage-selection", duration: DURATION, easing: "ease-out" },
  );
  const finish = () => {
    window.removeEventListener("scroll", interrupt, true);
    window.removeEventListener("resize", cancel);
    if (cancelCurrent === cancel) cancelCurrent = undefined;
  };
  const cancel = () => {
    animation.cancel();
    finish();
  };
  const interrupt = (event: Event) => {
    if (
      event.target === document ||
      (event.target instanceof Element && event.target.hasAttribute("data-reader-scroll"))
    )
      cancel();
  };
  // Scrolling takes precedence over selection feedback.
  window.addEventListener("scroll", interrupt, { capture: true, passive: true });
  window.addEventListener("resize", cancel);
  cancelCurrent = cancel;
  animation.onfinish = finish;
  animation.oncancel = finish;
  return cancel;
}
