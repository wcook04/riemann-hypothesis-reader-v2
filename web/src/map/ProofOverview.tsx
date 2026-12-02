import { useTopics, topicFor } from "../topics/useTopics";
import { useMemo, useState } from "react";
import { GraphCanvas } from "./GraphCanvas";
import type { SceneEdge } from "./scene";
import { address, type MapData } from "./model";

const goal = "goal:rh";
// These landmarks come from the editorial reading route. Their connections are
// recovered from the directed inference records, including the intermediate steps.
const landmarks = new Set([
  goal,
  "sec:box:corollary:1",
  "thm:criterion",
  "lem:landau",
  "thm:choice",
  "thm:onesided",
  "eq:M",
  "thm:A",
  "thm:B",
  "passage:integral-forms-long",
  "eq:seesaw",
  "eq:normalform",
  "eq:CSdet",
  "prop:twoscale",
]);
const compact: Record<string, string> = {
  "sec:box:corollary:1": "Ordinary RH from the bound",
  "thm:criterion": "One-sided criterion",
  "thm:onesided": "One-sided bound",
  "prop:twoscale": "Two-scale identity",
  "thm:choice": "Choice of twisting prime",
  "eq:CSdet": "Gram determinants",
  "eq:normalform": "Local theta normal form",
  "eq:seesaw": "Seesaw comparison",
  "eq:M": "Main inequality (M)",
  "passage:integral-forms-long": "Theorem C · Long forms",
};
type Trace = { from: string; to: string; via: string[] };
function project(map: MapData) {
  // Adapt the Library's treeModel.lensArgument. Stop at the nearest visible
  // landmark and preserve the shortest witness between the two endpoints.
  const keep = new Set([goal]),
    ends = [goal],
    edges: Trace[] = [];
  for (let i = 0; i < ends.length; i++) {
    const to = ends[i],
      seen = new Set([to]),
      queue = [{ at: to, via: [] as string[] }];
    for (let p = 0; p < queue.length; p++) {
      const { at, via } = queue[p];
      for (const e of map.entering.get(at) || []) {
        if (
          !["bounds", "chooses", "proves", "uses"].includes(e.relation || "") ||
          seen.has(e.from)
        )
          continue;
        seen.add(e.from);
        if (landmarks.has(e.from)) {
          edges.push({ from: e.from, to, via: [...via].reverse() });
          if (!keep.has(e.from)) {
            keep.add(e.from);
            ends.push(e.from);
          }
        } else queue.push({ at: e.from, via: [...via, e.from] });
      }
    }
  }
  return { ids: ends, edges };
}
export default function ProofOverview({ map }: { map: MapData }) {
  const topics = useTopics();
  const [selected, setSelected] = useState<SceneEdge | null>(null);
  const plan = useMemo(() => project(map), [map]);
  const title = (id: string) => compact[id] || map.title(id);
  const scene = useMemo(
    () => ({
      root: goal,
      overview: true,
      nodes: plan.ids.map((id) => ({
        id,
        title: title(id),
        tone: topicFor(topics, map.kind, id)?.tone,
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
    [plan, topics, map],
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
        onSelect={(id) => (window.location.hash = address("argument", id))}
        onEdge={setSelected}
      />
      {trace && (
        <p className="dm-trace" aria-live="polite">
          {[trace.from, ...trace.via, trace.to].map((id, i) => (
            <span key={id}>
              {i > 0 ? " → " : ""}
              <a href={address("argument", id)}>{title(id)}</a>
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
                  <a href={address("argument", id)}>{title(id)}</a>
                </span>
              ))}
            </li>
          ))}
        </ul>
      </details>
    </section>
  );
}
