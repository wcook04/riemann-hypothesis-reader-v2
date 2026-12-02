// Keep the whole equation selectable and readable when native MathML has an
// unbreakable inline run longer than its paragraph. Only those runs scroll.
export function fitWideMath(root: HTMLElement) {
  let lastWidth = -1;
  function fit(force = false) {
    const width = root.clientWidth;
    if (!width || (!force && width === lastWidth)) return;
    lastWidth = width;
    root
      .querySelectorAll<HTMLElement>(".wide-formula")
      .forEach((wrapper) => wrapper.replaceWith(...wrapper.childNodes));
    for (const math of root.querySelectorAll('math[display="inline"]')) {
      const block = math.closest<HTMLElement>("p,li,td,dd,summary") ?? root;
      const room =
        block.clientWidth -
        parseFloat(getComputedStyle(block).paddingLeft) -
        parseFloat(getComputedStyle(block).paddingRight);
      if (math.getBoundingClientRect().width <= room - 1) continue;
      const wrapper = document.createElement("span");
      wrapper.className = "wide-formula";
      wrapper.tabIndex = 0;
      wrapper.setAttribute("role", "group");
      wrapper.setAttribute("aria-label", "Scrollable formula");
      math.replaceWith(wrapper);
      wrapper.append(math);
    }
  }
  fit();
  const observer = new ResizeObserver(() => fit());
  observer.observe(root);
  let alive = true;
  document.fonts.ready.then(() => {
    if (alive) fit(true);
  });
  return () => {
    alive = false;
    observer.disconnect();
  };
}
