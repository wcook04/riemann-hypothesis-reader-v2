import type { Page } from "../api";
import { topicFor, type Topic, type TopicData } from "./useTopics";
import { installStatementTicks } from "./statementTicks";
import "./topics.css";

// The labelled swatch row comes from Frontier Essay Reader's Contents & topics.
export function TopicsLegend({
  topics,
  active,
  onTopic,
}: {
  topics?: TopicData;
  active?: string | null;
  onTopic: (id: string) => void;
}) {
  if (!topics) return null;
  return (
    <div
      className="topics-key"
      role="group"
      aria-label="Filter by mathematical topic"
    >
      {topics.topics.map((topic) => (
        <button
          key={topic.id}
          type="button"
          className="topics__row"
          data-tone={topic.tone}
          aria-pressed={active === topic.id}
          onClick={() => onTopic(topic.id)}
        >
          <span className="topic__dot" aria-hidden="true" />
          <span className="topics__label">{topic.name}</span>
        </button>
      ))}
    </div>
  );
}

type TopicAnchor = { topic: Topic; key: string };
type Paint = TopicAnchor & { start: number; end: number };
const textSelector = "button,a,.rh-math,script,style,pre,textarea";

function textParts(root: Node): Text[] {
  if (root.nodeType === Node.TEXT_NODE) return [root as Text];
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const found: Text[] = [];
  for (let node = walker.nextNode(); node; node = walker.nextNode())
    found.push(node as Text);
  return found;
}

// Older documents have only the end button. Paint a word span in that case
// only when its exact prose occurs once, allowing typographic apostrophes and
// line wrapping. Formula fragments keep the evidence control when ambiguous.
function literalRange(el: Element, quote: string): Range | undefined {
  if (!quote || /[\\${}]/.test(quote)) return;
  const parts = quote
    .trim()
    .split(/\s+/)
    .map((word) =>
      word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/['’]/g, "['’]"),
    );
  const regex = new RegExp(parts.join("\\s+"), "gi");
  let result: Range | undefined;
  for (const node of textParts(el)) {
    if (node.parentElement?.closest(textSelector)) continue;
    for (const match of node.data.matchAll(regex)) {
      if (result) return;
      result = document.createRange();
      result.setStart(node, match.index);
      result.setEnd(node, match.index + match[0].length);
    }
  }
  return result;
}

function label(element: Element, [{ topic, key }, ...overlap]: TopicAnchor[]) {
  element.setAttribute("data-tone", String(topic.tone));
  element.setAttribute("data-topic", topic.id);
  element.setAttribute("data-topic-anchor", key);
  if (overlap.length)
    element.setAttribute("data-topic-anchors", overlap.map((anchor) => anchor.key).join(" "));
}

function labelledEquation(mark: HTMLButtonElement, quote: string) {
  // A structural TeX quote has no printed text range. Verify the source label
  // on the adjacent display before making the equation another way to open it.
  const id = /^\\begin\{equation\}\s*\\label\{([^}]+)\}$/.exec(quote)?.[1];
  if (!id) return;
  const equation = mark.parentElement?.previousElementSibling;
  if (!equation?.matches(".rh-equation")) return;
  if (equation.querySelector("#" + CSS.escape("loc-" + id))) {
    return equation.querySelector('.rh-math[data-display="block"]');
  }
}

// Read the two positions produced during TeX conversion; no matching against
// rendered equation typography is needed. Split ordinary text at the exact
// range boundary, and keep indivisible mathematical expressions intact.
export function decoratePaper(el: HTMLElement, page: Page, topics?: TopicData) {
  if (!topics) return () => {};
  const pieces = new Map<Text, Paint[]>();
  const math = new Map<Element, TopicAnchor[]>();
  const markFormula = (formula: Element, anchor: TopicAnchor) => {
    const matches = math.get(formula);
    if (!matches) math.set(formula, [anchor]);
    else if (matches.at(-1)?.key !== anchor.key) matches.push(anchor);
  };
  const controls = new Map<string, HTMLButtonElement>();
  const paintedWords: HTMLSpanElement[] = [];
  const starts = new Map(
    Array.from(
      el.querySelectorAll<HTMLElement>("[data-topic-start]"),
      (node) => [node.dataset.topicStart!, node],
    ),
  );

  for (const mark of el.querySelectorAll<HTMLButtonElement>(
    "button[data-anchor]",
  )) {
    const key = mark.dataset.anchor!;
    const group = page.anchors[key];
    if (!group) continue;
    const topic =
      group.records.map((id) => topicFor(topics, "record", id)).find(Boolean) ??
      group.expansions
        .map((id) => topicFor(topics, "expansion", id))
        .find(Boolean);
    if (!topic) continue;
    controls.set(key, mark);
    mark.dataset.tone = String(topic.tone);
    mark.dataset.topic = topic.id;
    let range: Range | undefined;
    const start = starts.get(key);
    if (
      start &&
      start.compareDocumentPosition(mark) & Node.DOCUMENT_POSITION_FOLLOWING
    ) {
      range = document.createRange();
      range.setStartAfter(start);
      range.setEndBefore(mark);
    } else {
      range = literalRange(el, group.quote);
    }
    if (!range || range.collapsed) {
      const equation = labelledEquation(mark, group.quote);
      if (equation) markFormula(equation, { topic, key });
      continue;
    }
    for (const node of textParts(range.commonAncestorContainer)) {
      if (
        !range.intersectsNode(node) ||
        !node.data.trim() ||
        node.parentElement?.closest("button,a,script,style,pre")
      )
        continue;
      const from = range.startContainer === node ? range.startOffset : 0;
      const to = range.endContainer === node ? range.endOffset : node.length;
      if (to <= from) continue;
      const part = { start: from, end: to, topic, key };
      const formula = node.parentElement?.closest(".rh-math");
      if (formula) {
        markFormula(formula, part);
        continue;
      }
      const spans = pieces.get(node) || [];
      spans.push(part);
      pieces.set(node, spans);
    }
  }
  for (const [node, spans] of pieces) {
    const points = [
      ...new Set([0, node.length, ...spans.flatMap((s) => [s.start, s.end])]),
    ].sort((a, b) => a - b);
    const frag = document.createDocumentFragment();
    for (let i = 1; i < points.length; i++) {
      const start = points[i - 1],
        end = points[i],
        text = node.data.slice(start, end);
      const covers = spans
        .filter((s) => s.start <= start && s.end >= end)
        .sort((a, b) => a.end - a.start - (b.end - b.start));
      if (!covers.length || !text.trim()) {
        frag.append(text);
        continue;
      }
      const words = document.createElement("span");
      words.className = "topic-phrase";
      // Keep the narrowest click target while highlighting all the words of a wider selection.
      label(words, covers);
      paintedWords.push(words);
      words.textContent = text;
      frag.append(words);
    }
    node.replaceWith(frag);
  }
  for (const [formula, anchors] of math) {
    formula.classList.add("topic-formula");
    label(formula, anchors);
  }
  const marked = [...paintedWords, ...math.keys()];
  // Keep an explicit mark whenever an overlap or structural-only anchor has
  // no surviving printed span. Expansion-only and combined controls stay intact.
  for (const word of marked) {
    const key = word.getAttribute("data-topic-anchor")!;
    if (!page.anchors[key].expansions.length)
      controls.get(key)!.dataset.phraseMark = "";
  }
  const clearTicks = installStatementTicks(el, marked);
  const pick = (event: MouseEvent) => {
    if (
      event.defaultPrevented ||
      window.getSelection()?.toString() ||
      el.closest("[data-quiet]")
    )
      return;
    const target =
      event.target instanceof Element &&
      event.target.closest("[data-topic-anchor]");
    if (target && !target.closest("a,button")) {
      const mark = controls.get(target.getAttribute("data-topic-anchor")!);
      if (mark) {
        event.stopPropagation();
        mark.click();
      }
    }
  };
  el.addEventListener("click", pick);
  return () => {
    el.removeEventListener("click", pick);
    clearTicks();
    const parents = new Set<ParentNode>();
    for (const words of paintedWords) {
      if (words.parentNode) parents.add(words.parentNode);
      words.replaceWith(...words.childNodes);
    }
    for (const parent of parents) parent.normalize();
    for (const formula of math.keys()) {
      formula.classList.remove("topic-formula");
      for (const attr of ["data-tone", "data-topic", "data-topic-anchor", "data-topic-anchors"])
        formula.removeAttribute(attr);
    }
    for (const mark of controls.values()) {
      delete mark.dataset.phraseMark;
      delete mark.dataset.topic;
      delete mark.dataset.tone;
    }
  };
}
