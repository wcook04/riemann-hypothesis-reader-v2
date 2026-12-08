import { breakForms, stackAlignment } from "./texBreaks";
import { FIT_FLOOR, NUMBER_GAP, scaleToFit } from "./layout";
import { expandFormula } from "./formulaDialog";

type Variant = { content: Element; numberedRows?: number[]; width?: number };
type Equation = { fit: (force?: boolean) => void; destroy: () => void };

let typesetter: typeof import("katex").default | undefined;
let loading: Promise<void> | undefined;

function loadTypesetter() {
  return (loading ??= import("katex").then((module) => {
    typesetter = module.default;
  }));
}

function alternative(tex: string): Element | undefined {
  try {
    const template = document.createElement("template");
    template.innerHTML = typesetter!.renderToString(tex, {
      displayMode: true,
      trust: false,
      strict: "ignore",
    });
    return template.content.firstElementChild ?? undefined;
  } catch {
    return undefined;
  }
}

function equationNumbers(math: HTMLElement) {
  const next = math.nextElementSibling;
  if (
    !(next instanceof HTMLSpanElement) ||
    !next.querySelector(":scope > .equation-number")
  )
    return;
  return Array.from(next.children).every((child) =>
    child.matches(".reference-target,.equation-number"),
  )
    ? next
    : undefined;
}

export function prepareDisplay(math: HTMLElement): Equation | undefined {
  const original = math.firstElementChild;
  const source = original?.querySelector(
    'annotation[encoding="application/x-tex"]',
  )?.textContent;
  if (!original || !source) return;

  const numbers = equationNumbers(math);
  const tags = [
    ...(numbers?.querySelectorAll<HTMLElement>(".equation-number") ?? []),
  ];
  const labels = tags.map((tag) => tag.textContent || "").filter(Boolean);
  const box = document.createElement("span");
  box.className = "rh-equation";
  const body = document.createElement("span");
  body.className = "rh-equation-body";
  math.before(box);
  body.append(math);
  box.append(body);
  if (numbers) {
    numbers.classList.add("rh-equation-numbers");
    box.append(numbers);
  }
  const expand = document.createElement("button");
  expand.type = "button";
  expand.className = "rh-equation-expand";
  expand.textContent = "Expand";
  expand.setAttribute("aria-haspopup", "dialog");
  expand.setAttribute(
    "aria-label",
    labels.length ? "Expand equation " + labels.join(", ") : "Expand formula",
  );
  expand.hidden = true;
  let dialog: HTMLDialogElement | undefined;
  expand.onclick = () => {
    dialog = expandFormula(
      expand,
      math,
      variants.map((v) => v.content),
      labels,
    );
  };
  box.append(expand);
  const variants: Variant[] = [{ content: original }];
  let prepared = false;
  let live = true;
  let brokenForms: { tex: string; numberedRows?: number[] }[] = [];
  let rendered = false;
  let selected = 0;
  let lastWidth = -1;
  let baseSize = 0;

  function show(index: number) {
    if (selected === index) return;
    math.replaceChildren(variants[index].content);
    selected = index;
  }
  function size(index: number) {
    const form = variants[index];
    if (form.width == null) {
      show(index);
      math.style.fontSize = "";
      form.width = math.getBoundingClientRect().width;
    }
    return form.width;
  }
  function alternatives() {
    if (!prepared) {
      prepared = true;
      const stacked = stackAlignment(source!);
      if (stacked) brokenForms = [stacked];
      else if (tags.length <= 1)
        brokenForms = breakForms(source!, { number: false }).map((tex) => ({ tex }));
    }
    if (rendered || !brokenForms.length) return;
    rendered = true;
    if (!typesetter) {
      void loadTypesetter()
        .then(() => {
          if (!live) return;
          rendered = false;
          fit(true);
        })
        .catch(() => {
          /* The original typeset formula and its source remain available. */
        });
      return;
    }
    // A display is typeset only on its first need for a broken form.
    for (const { tex, numberedRows } of brokenForms) {
      const content = alternative(tex);
      const annotation = content?.querySelector('annotation[encoding="application/x-tex"]');
      if (content && annotation) {
        annotation.textContent = source!;
        variants.push({ content, numberedRows });
      }
    }
  }

  function fit(force = false) {
    const width = box.clientWidth;
    if (!width || (!force && Math.abs(lastWidth - width) < 1)) return;
    lastWidth = width;
    if (force || !baseSize) {
      math.style.fontSize = "";
      baseSize = parseFloat(getComputedStyle(math).fontSize);
      for (const variant of variants) delete variant.width;
    }
    if (numbers) {
      delete numbers.dataset.multi;
      numbers.style.width = "";
    }
    const tagWidth = tags.length
      ? Math.ceil(
          Math.max(...tags.map((tag) => tag.getBoundingClientRect().width)),
        )
      : 0;
    const available = width - 2;
    let choice = 0;
    let fit = scaleToFit(size(0), tagWidth, available);
    const originalScale = fit.scale;
    if (fit.scale < FIT_FLOOR) {
      alternatives();
      for (let i = 1; i < variants.length; i++) {
        const next = scaleToFit(size(i), tagWidth, available);
        if (next.scale > fit.scale) {
          choice = i;
          fit = next;
        }
        if (next.scale >= FIT_FLOOR) break;
      }
    }
    show(choice);
    // Very wide structured matrices retain a readable minimum and can be opened
    // at full size. Only that formula's viewport may scroll.
    const minimumScale = 0.78;
    let scale = Math.max(minimumScale, Math.min(1, fit.scale));
    const applySize = () => {
      math.style.fontSize =
        scale < 1 ? Math.floor(baseSize * scale * 100) / 100 + "px" : "";
    };
    applySize();
    box.style.setProperty(
      "--tag-reserve",
      tagWidth && !fit.start ? tagWidth + NUMBER_GAP + "px" : "0px",
    );
    if (fit.start) box.dataset.align = "start";
    else delete box.dataset.align;
    if (tagWidth && numbers) numbers.style.width = tagWidth + "px";
    // Correct for rendered widths and rounding while keeping a readable minimum.
    const painted = () => Math.max(body.scrollWidth, math.getBoundingClientRect().width);
    const room = body.clientWidth;
    const actual = painted();
    if (actual > room + 1 && scale > minimumScale) {
      scale = Math.max(minimumScale, scale * (room - 2) / actual);
      applySize();
    }
    if (choice) box.dataset.form = String(choice);
    else delete box.dataset.form;
    box.dataset.fit = choice ? "reflowed" : scale < 1 ? "scaled" : "original";
    if (tagWidth && numbers) {
      if (tags.length > 1) {
        // A KaTeX alignment lays each column out with the same row baselines.
        const column = math.querySelector(".katex-html .mtable > .col-align-r");
        const rows = Array.from(
          column?.querySelectorAll(":scope > .vlist-t > .vlist-r > .vlist > span > .pstrut") ?? [],
        );
        const numbered = variants[choice].numberedRows ?? tags.map((_, i) => i);
        if (numbered.every((i) => rows[i])) {
          numbers.dataset.multi = "";
          const top = numbers.getBoundingClientRect().top;
          numbered.forEach((row, i) => {
            const baseline = rows[row].getBoundingClientRect().bottom;
            tags[i].style.setProperty(
              "--row-centre",
              baseline - tags[i].getBoundingClientRect().height * 0.3 - top + "px",
            );
          });
        }
      }
    }
    const overflow = painted() > body.clientWidth + 1;
    if (overflow) {
      body.tabIndex = 0;
      body.setAttribute("role", "region");
      body.setAttribute("aria-label", "Scrollable formula");
    } else {
      body.removeAttribute("tabindex");
      body.removeAttribute("role");
      body.removeAttribute("aria-label");
    }
    expand.hidden = originalScale >= FIT_FLOOR && !overflow;
  }
  return {
    fit,
    destroy() {
      live = false;
      if (dialog?.isConnected) dialog.close();
      show(0);
      math.style.fontSize = "";
      box.before(math);
      if (numbers) {
        numbers.classList.remove("rh-equation-numbers");
        delete numbers.dataset.multi;
        numbers.style.width = "";
        tags.forEach((tag) => tag.style.removeProperty("--row-centre"));
        box.before(numbers);
      }
      box.remove();
    },
  };
}
