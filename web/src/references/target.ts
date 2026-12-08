import { load, type Index, type Page } from "../api";
import { resolveLinks } from "../navigation";

const environments: Record<string, string> = {
  thm: "theorem",
  lem: "lemma",
  prop: "proposition",
  cor: "corollary",
  rem: "remark",
};

export function eligible(link: HTMLAnchorElement, index: Index) {
  const key = link.dataset.label;
  if (!key) return false;
  const kind = key.split(":")[0];
  const record = index.labels[key];
  return (
    (kind === "eq" || kind in environments) &&
    !!record?.number &&
    record.id === link.dataset.targetId &&
    record.kind === link.dataset.targetKind
  );
}

const documents = new WeakMap<Page, Document>();
export type Target = { title: string; html: string };

export async function referenceTarget(
  key: string,
  current: Page,
  index: Index,
): Promise<Target | undefined> {
  const dest = index.labels[key];
  if (!dest?.number) return;
  const catalogue = dest.kind === "section" ? index.sections : index.expansions;
  const entry = catalogue.find((item) => item.id === dest.id);
  if (!entry) return;
  const page = dest.id === current.id ? current : await load<Page>(entry.file);
  if (page.id !== dest.id) return;
  let doc = documents.get(page);
  if (!doc) {
    doc = new DOMParser().parseFromString(page.html, "text/html");
    documents.set(page, doc);
  }
  const text = document.createElement("div");
  const kind = key.split(":")[0];
  let title: string;
  if (kind === "eq") {
    const marker = doc.getElementById("loc-" + key);
    const numbers = marker?.parentElement;
    const math = numbers?.previousElementSibling;
    if (
      !math?.matches('.rh-math[data-display="block"]') ||
      !math.getAttribute("data-source-labels")?.split(/\s+/).includes(key) ||
      !numbers ||
      !Array.from(numbers.querySelectorAll(".equation-number")).some(
        (n) => n.textContent === `(${dest.number})`,
      )
    )
      return;
    text.append(math.cloneNode(true), numbers.cloneNode(true));
    title = `Equation (${dest.number})`;
  } else {
    const type = environments[kind];
    if (!type) return;
    title = type[0].toUpperCase() + type.slice(1) + " " + dest.number;
    const block = doc.getElementById(key);
    if (
      !block?.classList.contains(type) ||
      block.querySelector("p > strong")?.textContent?.trim() !== title
    )
      return;
    text.append(block.cloneNode(true));
  }
  // A quotation carries the manuscript's typography and links. Passage controls,
  // reference anchors and source-coordinate identifiers belong to the original.
  text
    .querySelectorAll(
      "button[data-anchor],[data-topic-start],.reference-target",
    )
    .forEach((node) => node.remove());
  for (const node of text.querySelectorAll(
    "[id],[data-source-labels],[data-source-lines]",
  )) {
    node.removeAttribute("id");
    node.removeAttribute("data-source-labels");
    node.removeAttribute("data-source-lines");
  }
  resolveLinks(text, index);
  return { title, html: text.innerHTML };
}
