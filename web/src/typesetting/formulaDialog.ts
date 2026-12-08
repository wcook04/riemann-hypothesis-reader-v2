// Adapted from expandFormula in the earlier Euler/Navier–Stokes reader.
export function expandFormula(
  opener: HTMLButtonElement,
  math: HTMLElement,
  forms: readonly Element[],
  numbers: string[],
) {
  const dialog = document.createElement("dialog");
  dialog.className = "formula-dialog";
  const name = numbers.length
    ? (numbers.length === 1 ? "Equation " : "Equations ") + numbers.join(", ")
    : "Displayed formula";
  dialog.setAttribute("aria-label", name);
  const header = document.createElement("header");
  const heading = document.createElement("h2");
  heading.textContent = name;
  const close = document.createElement("button");
  close.type = "button";
  close.textContent = "Close";
  close.setAttribute("aria-label", "Close formula");
  header.append(heading, close);
  const sheet = document.createElement("div");
  sheet.className = "formula-dialog__sheet";
  sheet.tabIndex = 0;
  sheet.setAttribute("role", "region");
  sheet.setAttribute("aria-label", "Expanded mathematical expression");
  const copy = math.cloneNode(false) as HTMLElement;
  copy.removeAttribute("id");
  copy.className = "rh-math";
  copy.removeAttribute("style");
  for (const key of ["data-topic", "data-tone", "data-topic-anchor", "data-topic-anchors", "data-reading"])
    copy.removeAttribute(key);
  function showForm(index: number) {
    copy.replaceChildren(forms[index].cloneNode(true));
  }
  showForm(0);
  sheet.append(copy);
  const choice = document.createElement("button");
  choice.type = "button";
  choice.className = "formula-dialog__form";
  choice.textContent = "As written";
  choice.setAttribute("aria-pressed", "false");
  const controls = document.createElement("div");
  controls.className = "formula-dialog__controls";
  controls.append(choice);
  dialog.append(header, controls, sheet);
  const formulaWidth = () => Math.max(copy.scrollWidth, copy.getBoundingClientRect().width);
  function fit() {
    const room = sheet.clientWidth - 8;
    if (room < 1) return;
    copy.style.fontSize = "";
    const font = parseFloat(getComputedStyle(copy).fontSize);
    let best = 0,
      scale = 0;
    let originalWidth = 0;
    const asWritten = choice.getAttribute("aria-pressed") === "true";
    for (let i = 0; i < (asWritten ? 1 : forms.length); i++) {
      showForm(i);
      const width = formulaWidth();
      if (i === 0) originalWidth = width;
      const candidate = Math.min(1, room / Math.max(1, width));
      if (candidate > scale) {
        scale = candidate;
        best = i;
      }
      if (candidate >= 0.88) break;
    }
    showForm(best);
    if (!asWritten) {
      const applySize = () => {
        copy.style.fontSize = scale < 1 ? Math.floor(font * scale * 100) / 100 + "px" : "";
      };
      applySize();
      // KaTeX's ink and layout widths can round differently after scaling.
      const painted = formulaWidth();
      const overflow = sheet.scrollWidth - sheet.clientWidth;
      if (painted > room || overflow > 0) {
        scale *= (room - 2) / Math.max(painted, room + overflow);
        applySize();
      }
    }
    choice.hidden = originalWidth <= room;
    sheet.dataset.layout = asWritten ? "original" : "fit";
    sheet.scrollLeft = 0;
  }
  choice.addEventListener("click", () => {
    choice.setAttribute(
      "aria-pressed",
      String(choice.getAttribute("aria-pressed") !== "true"),
    );
    fit();
  });
  const observer = new ResizeObserver(fit);
  const source =
    math.getAttribute("data-source-tex") ||
    forms[0].querySelector("annotation")?.textContent;
  if (source) {
    const details = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = "TeX source";
    const pre = document.createElement("pre");
    pre.textContent = source;
    details.append(summary, pre);
    dialog.append(details);
  }
  close.addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (event) => {
    if (event.target !== dialog) return;
    const bounds = dialog.getBoundingClientRect();
    if (
      event.clientX < bounds.left ||
      event.clientX > bounds.right ||
      event.clientY < bounds.top ||
      event.clientY > bounds.bottom
    )
      dialog.close();
  });
  // Consume Escape here before it can also dismiss the evidence or the expansion.
  dialog.addEventListener("keydown", (event) => {
    if (event.key === "Escape") event.stopPropagation();
  });
  dialog.addEventListener(
    "close",
    () => {
      observer.disconnect();
      dialog.remove();
      if (opener.isConnected) opener.focus({ preventScroll: true });
    },
    { once: true },
  );
  document.body.append(dialog);
  dialog.showModal();
  fit();
  observer.observe(sheet);
  void document.fonts.ready.then(() => {
    if (dialog.open) fit();
  });
  close.focus({ preventScroll: true });
  return dialog;
}
