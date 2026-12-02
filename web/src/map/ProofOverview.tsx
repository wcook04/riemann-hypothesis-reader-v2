import type { Index } from "../api";
import { href, locate } from "../navigation";
import { useTopics, topicFor } from "../topics/useTopics";
import { useLayoutEffect, useMemo, useRef, useState } from "react";
import { GraphCanvas } from "./GraphCanvas";
import type { SceneEdge } from "./scene";
import { address } from "./model";
import "./map.css";

export default function ProofOverview({
  index,
  section,
  label,
  compact = false,
}: {
  index: Index;
  section?: string;
  label?: string;
  compact?: boolean;
}) {
  const topics = useTopics();
  const [selected, setSelected] = useState<SceneEdge | null>(null);
  const overview = useRef<HTMLElement>(null);
  useLayoutEffect(() => {
    if (compact) return;
    const pane = overview.current?.closest<HTMLElement>("[data-reader-scroll=dock]");
    if (pane) pane.scrollTop = 0;
  }, [section, compact]);
  const plan = index.overview;
  const { goal } = plan;
  const current =
    section && section !== "front"
      ? index.sections.find((entry) => entry.id === section)
      : undefined;
  const step = current && (label && plan.nodes.includes(label)
    ? { node: label, exact: true }
    : plan.bySection?.[current.id]);
  const landmark = step?.node ?? "";
  const title = (id: string) => plan.titles[id];
  const route = (id: string) => {
    const target = plan.routes[id];
    return (
      target &&
      locate(index, target, {
        label: target.label,
        anchor: target.anchor,
        record: target.record,
      })
    );
  };
  const link = (id: string) => {
    const target = route(id);
    return target ? <a href={href(target)}>{title(id)}</a> : title(id);
  };
  const scene = useMemo(
    () => ({
      root: goal,
      overview: true,
      nodes: plan.nodes.map((id) => ({
        id,
        title: title(id),
        tone: topicFor(topics, "argument", id)?.tone,
      })),
      edges: plan.edges.map((e) => ({
        key: e.from + ">" + e.to,
        from: e.from,
        to: e.to,
        rel: "uses",
        arrow: true,
        text: "uses",
        reads: [e.from, ...e.via, e.to].map(title).join(" → "),
        dashed: !!e.via.length,
      })),
    }),
    [plan, topics, goal],
  );
  const trace =
    selected &&
    plan.edges.find((e) => selected.from === e.from && selected.to === e.to);
  return (
    <section
      ref={overview}
      className="m-proof-overview"
      aria-label="Proof overview"
      data-compact={compact ? "" : undefined}
      data-reader-section={current?.id}
    >
      <header>
        <div>
          <h3>Proof overview</h3>
          {current && (
            <p className="overview-location">
              {current.title}
              {step && !step.exact && <span> · Near {title(landmark)}</span>}
            </p>
          )}
        </div>
        <a href={address("argument", landmark || goal)}>Whole map ↗</a>
      </header>
      <GraphCanvas
        model={scene}
        selected={landmark}
        onSelect={(id) => {
          const target = route(id);
          if (target) window.location.hash = href(target);
        }}
        onEdge={setSelected}
      />
      {trace && (
        <p className="dm-trace" aria-live="polite">
          {[trace.from, ...trace.via, trace.to].map((id, i) => (
            <span key={id}>
              {i > 0 ? " → " : ""}
              {link(id)}
            </span>
          ))}
        </p>
      )}
      <details className="m-traces">
        <summary>Follow the connections</summary>
        <p>
          Arrows lead from an input to the result it supports. Dashed lines pass
          through intermediate steps.
        </p>
        <ul>
          {plan.edges.map((e) => (
            <li key={e.from + e.to}>
              {[e.from, ...e.via, e.to].map((id, i) => (
                <span key={id}>
                  {i > 0 ? " → " : ""}
                  {link(id)}
                </span>
              ))}
            </li>
          ))}
        </ul>
      </details>
    </section>
  );
}
