import { useTopics, topicProps } from "../topics/useTopics";
import { useId, useLayoutEffect, useMemo, useRef, useState } from "react";
import { address, type MapData } from "./model";
import { reduceCrossings, type Adjacency } from "./order";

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
  // Longest dependency rank, as in layoutTree, keeps each input below every
  // consumer. The crossing sweeps originate in the same reader's map engine.
  const ranks = new Map([[goal, 0]]);
  for (let pass = 0; pass < keep.size; pass++) {
    let changed = false;
    for (const e of edges) {
      const r = ranks.get(e.to);
      if (r !== undefined && r + 1 > (ranks.get(e.from) ?? -1)) {
        ranks.set(e.from, r + 1);
        changed = true;
      }
    }
    if (!changed) break;
  }
  const seed: string[][] = [],
    up: Adjacency = new Map(),
    down: Adjacency = new Map();
  for (const id of ends) (seed[ranks.get(id)!] ??= []).push(id);
  // Reserve a narrow channel in each intervening row, using the Library's
  // layoutTree dummy-chain model. This keeps a crossing out of a third card.
  const channels = new Map<Trace, string[]>();
  for (const [index, edge] of edges.entries()) {
    const route: string[] = [];
    let prior = edge.from;
    for (let r = ranks.get(edge.from)! - 1; r > ranks.get(edge.to)!; r--) {
      const id = `§${index}/${r}`;
      seed[r].push(id);
      route.push(id);
    }
    channels.set(edge, route);
    for (const next of [...route, edge.to]) {
      const w = prior.startsWith("§") && next.startsWith("§") ? 2 : 1;
      up.set(prior, [...(up.get(prior) || []), { id: next, w }]);
      down.set(next, [...(down.get(next) || []), { id: prior, w }]);
      prior = next;
    }
  }
  return { edges, channels, layers: reduceCrossings(seed, up, down, 8).layers };
}
export default function ProofOverview({ map }: { map: MapData }) {
  const topics = useTopics();
  const plan = useMemo(() => project(map), [map]);
  const world = useRef<HTMLDivElement>(null);
  const [wires, setWires] = useState<{ d: string; edge: Trace }[]>([]);
  const marker = useId();
  const [zoom, setZoom] = useState(1);
  useLayoutEffect(() => {
    const w = world.current;
    if (!w) return;
    const draw = () => {
      const bounds = w.getBoundingClientRect(),
        boxes = new Map<string, DOMRect>();
      for (const n of w.querySelectorAll<HTMLElement>("[data-proof-vertex]"))
        boxes.set(n.dataset.proofVertex!, n.getBoundingClientRect());
      const next = plan.edges.flatMap((edge) => {
        const a = boxes.get(edge.from),
          b = boxes.get(edge.to);
        if (!a || !b) return [];
        let x = a.x + a.width / 2 - bounds.x;
        let y = a.top - bounds.y;
        let d = `M${x} ${y}`;
        for (const key of [...(plan.channels.get(edge) || []), edge.to]) {
          const box = boxes.get(key)!;
          const endX = box.x + box.width / 2 - bounds.x;
          const endY = box.bottom - bounds.y;
          const mid = (y + endY) / 2;
          d += ` C${x} ${mid},${endX} ${mid},${endX} ${endY}`;
          if (key !== edge.to) d += ` V${box.top - bounds.y}`;
          x = endX;
          y = box.top - bounds.y;
        }
        return [{ d, edge }];
      });
      setWires((prev) =>
        prev.length === next.length && prev.every((p, i) => p.d === next[i].d)
          ? prev
          : next,
      );
    };
    draw();
    const obs = new ResizeObserver(draw);
    obs.observe(w);
    for (const n of w.querySelectorAll<HTMLElement>("[data-proof-vertex]"))
      obs.observe(n);
    document.fonts?.addEventListener("loadingdone", draw);
    return () => {
      obs.disconnect();
      document.fonts?.removeEventListener("loadingdone", draw);
    };
  }, [plan, zoom]);
  return (
    <section className="m-proof-overview" aria-label="Proof overview">
      <header>
        <h3>Proof overview</h3>
        <div className="m-camera">
          <button
            onClick={() => setZoom((n) => Math.min(1.8, n + 0.2))}
            disabled={zoom >= 1.79}
            aria-label="Enlarge proof map"
          >
            +
          </button>
          <button
            onClick={() => setZoom((n) => Math.max(1, n - 0.2))}
            disabled={zoom <= 1}
            aria-label="Reduce proof map"
          >
            −
          </button>
          <button onClick={() => setZoom(1)}>Fit</button>
          <a
            href={address("argument", goal)}
            aria-label="Explore the argument map"
          >
            ↗
          </a>
        </div>
      </header>
      <div className="m-proof-viewport" tabIndex={0} aria-label="Proof diagram">
        <div
          className="m-proof-world"
          ref={world}
          style={{ width: `${zoom * 100}%`, fontSize: `${zoom}rem` }}
        >
          <svg className="m-wires" aria-hidden="true">
            <defs>
              <marker
                id={marker}
                markerWidth="6"
                markerHeight="6"
                refX="5"
                refY="3"
                orient="auto"
              >
                <path d="M0 0 L6 3 L0 6 z" />
              </marker>
            </defs>
            {wires.map(({ d, edge }) => (
              <path
                className={"m-wire " + (edge.via.length ? "via" : "")}
                key={edge.from + ">" + edge.to}
                d={d}
                markerEnd={"url(#" + marker + ")"}
              />
            ))}
          </svg>
          {plan.layers.map((layer, i) => (
            <div key={i} className="m-proof-layer">
              {layer.map((id) =>
                id.startsWith("§") ? (
                  <span
                    key={id}
                    data-proof-vertex={id}
                    className="m-proof-channel"
                    aria-hidden="true"
                  />
                ) : (
                  <a
                    href={address("argument", id)}
                    {...topicProps(topics, map.kind, id)}
                    data-proof-node={id}
                    data-proof-vertex={id}
                    className={"m-proof-node " + (id === goal ? "is-goal" : "")}
                    key={id}
                    title={map.title(id)}
                  >
                    {id === goal && <small>Main result</small>}
                    {compact[id] || map.title(id)}
                  </a>
                ),
              )}
            </div>
          ))}
        </div>
      </div>
      <details className="m-traces">
        <summary>Follow the connections</summary>
        <p>
          Arrows point from an input to the result it supports. A dashed line
          runs through the intermediate steps listed here.
        </p>
        <ul>
          {plan.edges.map((e) => (
            <li key={e.from + ">" + e.to}>
              {[e.from, ...e.via, e.to].map((id, i) => (
                <span key={id}>
                  {i > 0 ? " → " : ""}
                  <a href={address("argument", id)}>
                    {compact[id] || map.title(id)}
                  </a>
                </span>
              ))}
            </li>
          ))}
        </ul>
      </details>
    </section>
  );
}
