import { prepareDisplay } from "./typesetting/display";
import "./typesetting/display.css";

// Fit each source document when it first appears or its column changes width.
// Scrolling and opening a neighbouring source note require no re-typesetting.
export function fitWideMath(root: HTMLElement) {
  const displays = [
    ...root.querySelectorAll<HTMLElement>('.rh-math[data-display="block"]'),
  ]
    .map(prepareDisplay)
    .filter((value) => value !== undefined);
  const inline = [
    ...root.querySelectorAll<HTMLElement>('.rh-math[data-display="inline"]'),
  ];
  const wrapped = new Map<HTMLElement, HTMLElement>();
  let lastWidth = -1;
  let frame = 0;
  let live = true;
  function fit(force = false) {
    const width = root.clientWidth;
    if (!width || (!force && width === lastWidth)) return;
    lastWidth = width;
    for (const display of displays) display.fit(force);
    for (const math of inline) {
      const block = math.closest<HTMLElement>("p,li,td,dd,summary") ?? root;
      // Closed details are measured only when a reader opens them.
      if (!block.clientWidth) continue;
      const style = getComputedStyle(block);
      const room =
        block.clientWidth -
        parseFloat(style.paddingLeft) -
        parseFloat(style.paddingRight);
      const wrapper = wrapped.get(math);
      if (math.getBoundingClientRect().width <= room - 1) {
        if (wrapper) {
          wrapper.replaceWith(math);
          wrapped.delete(math);
        }
      } else if (!wrapper) {
        const next = document.createElement("span");
        next.className = "wide-formula";
        next.tabIndex = 0;
        next.setAttribute("role", "group");
        next.setAttribute("aria-label", "Scrollable formula");
        math.replaceWith(next);
        next.append(math);
        wrapped.set(math, next);
      }
    }
  }
  function schedule(force = false) {
    if (!live) return;
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      if (live) fit(force);
    });
  }
  const toggle = () => schedule(true);
  fit();
  const observer = new ResizeObserver(() => {
    if (root.clientWidth !== lastWidth) schedule();
  });
  observer.observe(root);
  root.addEventListener("toggle", toggle, true);
  document.fonts.ready.then(() => schedule(true));
  return () => {
    live = false;
    cancelAnimationFrame(frame);
    observer.disconnect();
    root.removeEventListener("toggle", toggle, true);
    for (const display of displays) display.destroy();
    for (const [math, wrapper] of wrapped) wrapper.replaceWith(math);
  };
}
