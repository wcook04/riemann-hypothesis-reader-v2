// Adapted from the sticky, independently scrolling essay contents.
import { useEffect, useRef, useState } from "react";
import { useTopics, topicProps } from "./topics/useTopics";
import { TopicsLegend } from "./topics/Topics";
import type { Index } from "./api";
import { visitSection } from "./family/manuscript";
import { href, type Route } from "./navigation";

export function Contents({ index, route }: { index: Index; route: Route }) {
  const topics = useTopics();
  const [active, setActive] = useState<string | null>(null);
  const sections = index.sections.filter(
    (section) => !active || topics?.by.section[section.id]?.includes(active),
  );
  const scroller = useRef<HTMLOListElement>(null);
  useEffect(() => {
    const box = scroller.current;
    const item = box?.querySelector('[aria-current="page"]');
    if (!box || !item) return;
    const a = item.getBoundingClientRect(),
      b = box.getBoundingClientRect();
    if (a.top < b.top + 4 || a.bottom > b.bottom - 4)
      box.scrollTop += a.top - b.top - b.height / 3;
  }, [route.section]);
  return (
    <nav className="contents" aria-label="Paper contents">
      <h2 className="rail-title">Contents</h2>
      <ol ref={scroller} className="toc">
        {sections.map((s) => (
          <li key={s.id} {...topicProps(topics, "section", s.id)}>
            <a
              aria-current={s.id === route.section ? "page" : undefined}
              href={href({ section: s.id })}
              onClick={(event) => {
                if (
                  s.id === route.section &&
                  !event.ctrlKey &&
                  !event.metaKey &&
                  !event.altKey &&
                  !event.shiftKey
                )
                  requestAnimationFrame(() => visitSection(s.id));
              }}
            >
              <span className="toc-no">{s.number ?? "·"}</span>
              <span className="topic-title">{s.title}</span>
            </a>
          </li>
        ))}
      </ol>
      {topics && (
        <>
          <h2 className="rail-title">Topics</h2>
          <TopicsLegend
            topics={topics}
            active={active}
            onTopic={(id) => setActive((previous) => (previous === id ? null : id))}
          />
        </>
      )}
    </nav>
  );
}
