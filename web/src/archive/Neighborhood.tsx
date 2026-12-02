// Adapted from Frontier Essay Reader's graph/LocalGraph.tsx and the Library FocusGraph.
// The text lays out first. Edges use the measured positions of the actual groups and
// subject. A narrow panel stacks the same groups vertically at the same reading size.
import { useLayoutEffect, useMemo, useRef, useState } from "react";
import {
  address,
  originalPlace,
  type Edge,
  type Graph,
  type Outline,
} from "./model";
import "./neighborhood.css";
import { topicProps, type TopicData } from "../topics/useTopics";

type Side = "before" | "after";
type Group = {
  key: string;
  side: Side;
  label: string;
  items: { id: string; title: string; description: string }[];
};
const verbs: Record<string, [string, string]> = {
  uses: ["Inputs", "Used by"],
  bounds: ["Bounds used here", "Bounds supplied to"],
  illustrates: ["Examples of this result", "Illustrates"],
  checks: ["Checks on this result", "Checks"],
  proves: ["Proof inputs", "Helps prove"],
  chooses: ["Choices used here", "Supplies a choice for"],
};
function groupsFor(edges: Edge[], id: string, o: Outline) {
  const byKey = new Map<string, Group>();
  for (const edge of edges) {
    if (edge.from !== id && edge.to !== id) continue;
    const side: Side = edge.to === id ? "before" : "after";
    const key = side + "-" + edge.relation;
    const label =
      verbs[edge.relation]?.[side === "before" ? 0 : 1] || edge.relation;
    const group = byKey.get(key) ?? { key, label, side, items: [] };
    const neighbor = side === "before" ? edge.from : edge.to;
    if (!group.items.some((item) => item.id === neighbor))
      group.items.push({
        id: neighbor,
        title: originalPlace(o, neighbor).title,
        description: edge.label,
      });
    byKey.set(key, group);
  }
  return [...byKey.values()];
}
interface Wire {
  key: string;
  d: string;
  head: string;
}
function measure(world: HTMLDivElement): Wire[] {
  const root = world.getBoundingClientRect();
  const main = world.querySelector<HTMLElement>(".nb-center");
  if (!main) return [];
  const vertical =
    getComputedStyle(world).getPropertyValue("--direction").trim() === "column";
  // Treat the flow axis as x. The same curve can then run right or down.
  function box(el: HTMLElement) {
    const b = el.getBoundingClientRect();
    return vertical
      ? { x: b.top - root.top, y: b.left - root.left, w: b.height, h: b.width }
      : { x: b.left - root.left, y: b.top - root.top, w: b.width, h: b.height };
  }
  const point = (x: number, y: number) =>
    vertical
      ? y.toFixed(1) + " " + x.toFixed(1)
      : x.toFixed(1) + " " + y.toFixed(1);
  const center = box(main),
    result: Wire[] = [];
  for (const side of ["before", "after"] as const) {
    const selector = vertical
      ? ".nb-" + side
      : '[data-neighbor-side="' + side + '"]';
    const els = [...world.querySelectorAll<HTMLElement>(selector)];
    els.forEach((el, i) => {
      const g = box(el),
        spread =
          els.length > 1
            ? (i / (els.length - 1) - 0.5) *
              Math.min(center.h - 14, (els.length - 1) * 12)
            : 0;
      const cy = center.y + center.h / 2 + spread,
        gy = g.y + g.h / 2;
      const x1 = side === "before" ? g.x + g.w : center.x + center.w,
        y1 = side === "before" ? gy : cy;
      const x2 = side === "before" ? center.x : g.x,
        y2 = side === "before" ? cy : gy;
      const end = x2 - 6,
        middle = (x1 + end) / 2;
      result.push({
        key: el.dataset.group || side,
        d:
          "M" +
          point(x1, y1) +
          " C" +
          point(middle, y1) +
          " " +
          point(middle, y2) +
          " " +
          point(end - 2, y2) +
          " L" +
          point(end, y2),
        head:
          "M" +
          point(x2, y2) +
          " L" +
          point(end, y2 - 3.5) +
          " L" +
          point(end, y2 + 3.5) +
          " Z",
      });
    });
  }
  return result;
}
export function Neighborhood({
  graph,
  id,
  outline,
  topics,
}: {
  graph: Graph;
  id: string;
  outline: Outline;
  topics?: TopicData;
}) {
  const world = useRef<HTMLDivElement>(null);
  const [wires, setWires] = useState<Wire[]>([]);
  const groups = useMemo(
    () => groupsFor(graph.edges, id, outline),
    [graph, id, outline],
  );
  useLayoutEffect(() => {
    const el = world.current;
    if (!el) return;
    const redraw = () => setWires(measure(el));
    const resize = new ResizeObserver(redraw);
    resize.observe(el);
    el.querySelectorAll<HTMLElement>(".nb-group,.nb-center").forEach((node) =>
      resize.observe(node),
    );
    redraw();
    return () => resize.disconnect();
  }, [groups]);
  if (!groups.length)
    return (
      <p className="archive-meta">
        The editors recorded no neighboring result here.
      </p>
    );
  const cols = (side: Side) => {
    const local = groups.filter((g) => g.side === side);
    return (
      local.length > 0 && (
        <div className={"nb-side nb-" + side}>
          {local.map((group) => (
            <div
              className="nb-group"
              key={group.key}
              data-group={group.key}
              data-neighbor-side={side}
            >
              <span className="nb-label">{group.label}</span>
              <div className="nb-cards">
                {group.items.map((item) => (
                  <a
                    key={item.id}
                    {...topicProps(topics, "argument", item.id)}
                    className="nb-card"
                    href={address("argument", item.id)}
                    title={item.description}
                  >
                    {item.title}
                  </a>
                ))}
              </div>
            </div>
          ))}
        </div>
      )
    );
  };
  return (
    <figure className="nb" aria-label="Connected results">
      <figcaption>
        Connected results{" "}
        <a href={"#map/argument/" + encodeURIComponent(id)}>
          Open in the whole map ↗
        </a>
      </figcaption>
      <div className="nb-world" ref={world}>
        {cols("before")}
        <div className="nb-center" {...topicProps(topics, "argument", id)}>
          <span className="nb-label">Selected result</span>
          {originalPlace(outline, id).title}
        </div>
        {cols("after")}
        <svg aria-hidden="true" className="nb-wires">
          {wires.map((w) => (
            <g key={w.key}>
              <path d={w.d} />
              <path className="nb-head" d={w.head} />
            </g>
          ))}
        </svg>
      </div>
    </figure>
  );
}
