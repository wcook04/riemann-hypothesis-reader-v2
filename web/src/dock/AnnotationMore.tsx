// Frontier ComparePage.More opens the whole authored passage. The mathematical reader's
// brief/whole card supplies the compact state; its excerpt ends at a real sentence here.
import {
  useId,
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";
import type { Index } from "../api";
import { resolveLinks } from "../navigation";

/** Preserve complete sentences, including their links and mathematics. Only prose punctuation
 * can end a sentence; punctuation in the typeset equation or its TeX representation cannot. */
function shortLead(full: HTMLElement, lineHeight: number): string | undefined {
  const paragraph = full.querySelector("p");
  if (!paragraph) return;
  const range = document.createRange();
  range.setStartBefore(paragraph);
  const walk = document.createTreeWalker(paragraph, NodeFilter.SHOW_TEXT);
  let kept: Range | undefined;
  for (let at = walk.nextNode(); at; at = walk.nextNode()) {
    if (at.parentElement?.closest("math,.katex,code,svg")) continue;
    for (const ending of (at.textContent ?? "").matchAll(
      /[.!?][”’"']?(?=\s+[A-Z“‘(]|\s*$)/gu,
    )) {
      range.setEnd(at, ending.index + ending[0].length);
      if (kept && range.getBoundingClientRect().height > lineHeight * 2.2)
        break;
      kept = range.cloneRange();
    }
  }
  if (!kept && paragraph.nextElementSibling) {
    range.selectNode(paragraph);
    kept = range;
  }
  if (
    !kept ||
    full.getBoundingClientRect().height - kept.getBoundingClientRect().height <
      lineHeight * 1.8
  )
    return;
  const copy = document.createElement("div");
  copy.append(kept.cloneContents());
  return copy.innerHTML;
}

export default function AnnotationMore({
  children,
  index,
}: {
  children: ReactNode;
  index: Index;
}) {
  const full = useRef<HTMLDivElement>(null),
    intro = useRef<HTMLDivElement>(null);
  const [lead, setLead] = useState<string>();
  const [open, setOpen] = useState(false);
  const id = useId();
  const savedScroll = useRef<number | undefined>(undefined);
  useLayoutEffect(() => {
    if (open || savedScroll.current === undefined) return;
    const panel = full.current?.closest<HTMLElement>(".dock-reading");
    if (panel) panel.scrollTop = savedScroll.current;
    savedScroll.current = undefined;
  }, [open]);
  useLayoutEffect(() => {
    const el = full.current,
      rail = el?.closest(".right-rail");
    if (!el || !rail) return;
    const measure = () => {
      const box = el.getBoundingClientRect(),
        lineHeight = parseFloat(getComputedStyle(el).lineHeight);
      setLead(
        box.width > 0 &&
          box.width < 500 &&
          innerHeight <= 850 &&
          box.height > lineHeight * 5.4
          ? shortLead(el, lineHeight)
          : undefined,
      );
    };
    const sizes = new ResizeObserver(measure);
    sizes.observe(el);
    sizes.observe(rail);
    measure();
    return () => sizes.disconnect();
  }, []);
  useLayoutEffect(() => {
    if (intro.current) resolveLinks(intro.current, index);
  }, [lead, open, index]);
  const brief = !!lead && !open;
  return (
    <div className="dock-more" data-open={open ? "" : undefined}>
      <div
        className="dock-more__full"
        data-measure={brief ? "" : undefined}
        id={id}
        ref={full}
        aria-hidden={brief || undefined}
        inert={brief || undefined}
      >
        {children}
      </div>
      {brief && (
        <div
          className="dock-more__intro evidence-copy"
          ref={intro}
          dangerouslySetInnerHTML={{ __html: lead! }}
        />
      )}
      {lead && (
        <button
          className="more__head"
          type="button"
          aria-expanded={open}
          aria-controls={id}
          onClick={() => {
            if (!open)
              savedScroll.current =
                full.current?.closest<HTMLElement>(".dock-reading")?.scrollTop;
            setOpen(!open);
          }}
        >
          <svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true">
            <path
              d="M4.5 2.5 8 6 4.5 9.5"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
          {open ? "Show less" : "Show full annotation"}
        </button>
      )}
    </div>
  );
}
