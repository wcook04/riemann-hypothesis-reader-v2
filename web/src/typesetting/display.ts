import { breakForms } from "./texBreaks";
import { FIT_FLOOR, NUMBER_GAP, scaleToFit, stackAlignment } from "./layout";
import { expandFormula } from "./formulaDialog";

type Variant = { content: Element; width?: number };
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
    // The expanded Pandoc source uses standard LaTeX. KaTeX supplies only a
    // presentation tree for a line-broken form; the original semantic TeX stays.
    const template = document.createElement("template");
    template.innerHTML = typesetter!.renderToString(tex, {
      displayMode: true,
      output: "mathml",
      trust: false,
      strict: "ignore",
    });
    return (
      template.content.querySelector("math > semantics")?.firstElementChild ??
      undefined
    );
  } catch {
    return undefined;
  }
}

function equationNumbers(math: MathMLElement) {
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

export function prepareDisplay(math: MathMLElement): Equation | undefined {
  const semantics = math.querySelector(":scope > semantics");
  const original = semantics?.firstElementChild;
  if (!semantics || !original) return;
  const source = semantics.querySelector(
    'annotation[encoding="application/x-tex"]',
  )?.textContent;
  if (!source) return;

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
  let brokenForms: string[] = [];
  let rendered = false;
  let selected = 0;
  let lastWidth = -1;
  let baseSize = 0;

  function show(index: number) {
    if (selected === index) return;
    semantics!.firstElementChild!.replaceWith(variants[index].content);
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
      const stacked = stackAlignment(original!);
      if (stacked) variants.push({ content: stacked });
      if (tags.length <= 1)
        brokenForms = breakForms(source!, { number: false });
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
          /* Native MathML, full-size view and the source remain available offline. */
        });
      return;
    }
    // A display is typeset only on its first need for a broken form.
    for (const tex of brokenForms) {
      const content = alternative(tex);
      if (content) variants.push({ content });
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
    // Browser MathML need not scale proportionally. Use its painted width
    // to correct the estimate while keeping the same readable minimum.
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
        const table = math.querySelector("mtable");
        const rows = Array.from(table?.children ?? []);
        const organised = tags.map((_, i) =>
          rows.filter(
            (row, j) =>
              Number(row.getAttribute("data-equation-row") ?? j) === i,
          ),
        );
        if (organised.every((group) => group.length)) {
          numbers.dataset.multi = "";
          const top = numbers.getBoundingClientRect().top;
          organised.forEach((group, i) => {
            const [first, last] = [
              group[0].getBoundingClientRect(),
              group[group.length - 1].getBoundingClientRect(),
            ];
            tags[i].style.setProperty(
              "--row-centre",
              (first.top + last.bottom) / 2 - top + "px",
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
