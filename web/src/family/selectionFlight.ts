// Adapted from the Navier–Stokes reader's site/src/panels/flight.ts, Apache-2.0.
// The explicit paper click supplies the starting rectangle before React opens
// the record. Only a matching visible record can receive that selection.

const DURATION = 240;
const RAPID = 600;
const FRESH = 1200;
type Capture = { id: string; rect: DOMRect; fontSize: number; at: number };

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
  const rect = source.getBoundingClientRect();
  if (visible(source, rect)) {
    captured = {
      id,
      rect,
      fontSize: parseFloat(getComputedStyle(source).fontSize) || 16,
      at: now,
    };
  }
}

/** Fly the visible record heading from its clicked mark; leave focus in place. */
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
  const style = getComputedStyle(target);
  const scale = from.fontSize / (parseFloat(style.fontSize) || 16);
  const dx = from.rect.left - to.left,
    dy = from.rect.top - to.top;
  if (Math.hypot(dx, dy) < 8) return;

  const ghost = target.cloneNode(false) as HTMLElement;
  ghost.textContent = target.textContent;
  ghost.removeAttribute("id");
  ghost.removeAttribute("tabindex");
  ghost.setAttribute("aria-hidden", "true");
  ghost.classList.add("selection-flight");
  Object.assign(ghost.style, {
    position: "fixed",
    left: `${to.left}px`,
    top: `${to.top}px`,
    width: `${to.width}px`,
    margin: "0",
    color: style.color,
    font: style.font,
    letterSpacing: style.letterSpacing,
    textTransform: style.textTransform,
    transformOrigin: "0 0",
    pointerEvents: "none",
    zIndex: "60",
  });
  document.body.appendChild(ghost);
  const originalOpacity = target.style.opacity;
  target.style.opacity = "0";
  const ease =
    getComputedStyle(document.documentElement)
      .getPropertyValue("--ease-move")
      .trim() || "ease-in-out";
  const animation = ghost.animate(
    [
      {
        transform: `translate(${dx}px, ${dy}px) scale(${scale})`,
        opacity: 0.9,
      },
      { transform: "translate(0, 0) scale(1)", opacity: 1 },
    ],
    { duration: DURATION, easing: ease, fill: "both" },
  );

  const finish = () => {
    window.removeEventListener("scroll", interrupt, true);
    window.removeEventListener("resize", cancel);
    if (!ghost.isConnected) return;
    target.style.opacity = originalOpacity;
    ghost.remove();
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
  // A moving scrollport makes the flight's fixed start or end point stale.
  window.addEventListener("scroll", interrupt, { capture: true, passive: true });
  window.addEventListener("resize", cancel);
  cancelCurrent = cancel;
  animation.onfinish = finish;
  animation.oncancel = finish;
  return cancel;
}
