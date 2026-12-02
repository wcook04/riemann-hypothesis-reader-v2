import type { Index } from "../api";
import { href, locate } from "../navigation";
import { useTopics, topicFor } from "../topics/useTopics";
import { useMemo, useState } from "react";
import { GraphCanvas } from "./GraphCanvas";
import type { SceneEdge } from "./scene";
import { address } from "./model";

export default function ProofOverview({ index }: { index: Index }) {
  const topics = useTopics();
  const [selected, setSelected] = useState<SceneEdge | null>(null);
  const plan = index.overview;
  const { goal } = plan;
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
    <section className="m-proof-overview" aria-label="Proof overview">
      <header>
        <h3>Proof overview</h3>
        <a href={address("argument", goal)}>Whole map ↗</a>
      </header>
      <GraphCanvas
        model={scene}
        selected={goal}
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
