import { useLayoutEffect, useState, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { useFile } from "../api";
import { address } from "../archive/model";
import "./comparisons.css";

type OriginalResult = { id: string; title: string; page: number };
type Links = Record<string, { owner: string; results: OriginalResult[] }>;
type Context = { owner: string; label?: string; quote?: string; inPaper?: boolean };

function AfterResult({ owner, label, children }: { owner: string; label: string; children: ReactNode }) {
  const [slot, setSlot] = useState<HTMLDivElement | null>(null);
  useLayoutEffect(() => {
    const paper = document.getElementById("paper");
    if (!paper) return;
    const insert = () => {
      const scope = paper.querySelector(`[data-document="${CSS.escape(owner)}"]`);
      const mark = scope?.querySelector("#" + CSS.escape("loc-" + label));
      if (!scope || !mark) return false;
      // Theorem bookmarks precede their numbered block. Equation bookmarks live inside it.
      const numbered = mark.nextElementSibling;
      const block = numbered?.id === label ? numbered
        : mark.closest("table") ?? mark.closest("p,li,div,section");
      const target = block && block !== scope && scope.contains(block) ? block : mark;
      target.after(host);
      setSlot(host);
      return true;
    };
    const host = document.createElement("div");
    const observer = new MutationObserver(() => { if (insert()) observer.disconnect(); });
    // An independently fetched expansion can mount after its containing section.
    if (!insert()) observer.observe(paper, { childList: true, subtree: true });
    return () => { observer.disconnect(); host.remove(); };
  }, [owner, label]);
  return slot ? createPortal(children, slot) : null;
}

export function ComparisonLinks({ owner, label, quote, inPaper }: Context) {
  // A selected phrase has priority over a label left in the URL by navigation.
  const labels = quote !== undefined
    ? Array.from(quote.matchAll(/\\label\{([^}]+)\}/g), (match) => match[1])
    : label ? [label] : [];
  const data = useFile<Links>(labels.length ? "./data/comparison-links.json" : undefined)?.value;
  if (!data) return null;
  const results = new Map<string, OriginalResult>();
  for (const key of labels) {
    const entry = data[key];
    if (entry?.owner === owner) {
      for (const row of entry.results) results.set(row.id, row);
    }
  }
  if (!results.size) return null;
  const disclosure = (
    <details className="comparison-links" key={owner + "/" + labels.join("/")}>
      <summary>Compare earlier editions</summary>
      <p>Results grouped at this anchor in the author’s outline, with their wording in the full editorial edition.</p>
      <ul>
        {Array.from(results.values(), (row) => (
          <li key={row.id}>
            <a href={address("comparisons", row.id)}>{row.title}</a>
            <span>p. {row.page}</span>
          </li>
        ))}
      </ul>
    </details>
  );
  return inPaper && label
    ? <AfterResult owner={owner} label={label} key={owner + "/" + label}>{disclosure}</AfterResult>
    : disclosure;
}
