import { useTopics, topicProps } from "../topics/useTopics";
import { useId, useLayoutEffect, useRef, useState } from "react";
import { address, relation, type Edge, type MapData } from "./model";
import "./map.css";

type Neighbor = { id: string; edges: Edge[] };
function grouped(edges: Edge[], side: "from" | "to"): Neighbor[] {
  const groups = new Map<string, Edge[]>();
  for (const edge of edges) {
    const other = edge[side];
    if (groups.has(other)) groups.get(other)!.push(edge);
    else groups.set(other, [edge]);
  }
  return [...groups.entries()].map(([id, rows]) => ({ id, edges: rows }));
}

// Adapted from the paired essay reader's LocalGraph and the Library's FocusGraph.
// Measure the wrapped HTML labels after layout. Each path leaves and enters a card
// orthogonally; rotated coordinates give the narrow-screen drawing the same direction.
function curve(start: number[], end: number[], vertical: boolean) {
  const mid = (start[vertical ? 1 : 0] + end[vertical ? 1 : 0]) / 2;
  const a = vertical ? [start[0], mid] : [mid, start[1]];
  const b = vertical ? [end[0], mid] : [mid, end[1]];
  return `M ${start.join(" ")} C ${a.join(" ")}, ${b.join(" ")}, ${end.join(" ")}`;
}
export function Neighborhood({
  map,
  id,
  compact = false,
  relationFilter = "",
}: {
  map: MapData;
  id: string;
  compact?: boolean;
  relationFilter?: string;
}) {
  const topics = useTopics();
  const world = useRef<HTMLDivElement>(null);
  const marker = useId();
  const [wires, setWires] = useState<string[]>([]);
  const limit = compact ? 1 : 4;
  const matches = (e: Edge) =>
    !relationFilter || relation(e) === relationFilter;
  const before = grouped((map.entering.get(id) || []).filter(matches), "from");
  const after = grouped((map.leaving.get(id) || []).filter(matches), "to");
  useLayoutEffect(() => {
    const root = world.current;
    if (!root) return;
    const measure = () => {
      const origin = root.getBoundingClientRect();
      const focus = root
        .querySelector<HTMLElement>("[data-map-focus]")
        ?.getBoundingClientRect();
      if (!focus) return;
      const vertical =
        getComputedStyle(root).getPropertyValue("--map-vertical").trim() ===
        "1";
      const port = (box: DOMRect, end: boolean) =>
        vertical
          ? [
              box.x + box.width / 2 - origin.x,
              (end ? box.bottom : box.top) - origin.y,
            ]
          : [
              (end ? box.right : box.left) - origin.x,
              box.y + box.height / 2 - origin.y,
            ];
      const paths = Array.from(
        root.querySelectorAll<HTMLElement>("[data-map-side]"),
        (el) => {
          const box = el.getBoundingClientRect();
          const input = el.dataset.mapSide === "from";
          return curve(
            port(input ? box : focus, true),
            port(input ? focus : box, false),
            vertical,
          );
        },
      );
      setWires((old) => (paths.join("|") === old.join("|") ? old : paths));
    };
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(root);
    for (const element of root.querySelectorAll<HTMLElement>(".m-node"))
      observer.observe(element);
    document.fonts?.addEventListener("loadingdone", measure);
    return () => {
      observer.disconnect();
      document.fonts?.removeEventListener("loadingdone", measure);
    };
  }, [id, relationFilter, map, compact]);
  const column = (list: Neighbor[], side: "from" | "to") => (
    <div className={"m-column m-" + side}>
      {list.slice(0, limit).map((n) => (
        <a
          href={address(map.kind, n.id)}
          key={n.id}
          {...topicProps(topics, map.kind, n.id)}
          className="m-node"
          data-map-side={side}
        >
          <small>{[...new Set(n.edges.map(relation))].join(" · ")}</small>
          <span>{map.title(n.id)}</span>
        </a>
      ))}
    </div>
  );
  return (
    <div className={"m-diagram-wrap" + (compact ? " m-compact" : "")}>
      <div
        className="m-diagram"
        ref={world}
        aria-label={"Connections at " + map.title(id)}
      >
        <svg className="m-wires" aria-hidden="true">
          <defs>
            <marker
              id={marker}
              markerWidth="8"
              markerHeight="8"
              refX="7"
              refY="4"
              orient="auto"
            >
              <path d="M0 0 L8 4 L0 8 z" />
            </marker>
          </defs>
          {wires.map((d, i) => (
            <path
              key={i}
              className="m-wire"
              d={d}
              markerEnd={"url(#" + marker + ")"}
            />
          ))}
        </svg>
        {column(before, "from")}
        <a
          href={address(map.kind, id)}
          {...topicProps(topics, map.kind, id)}
          className="m-node m-focus"
          data-map-focus="true"
        >
          <small>{compact ? "Argument map" : "Selected"}</small>
          <strong>{map.title(id)}</strong>
        </a>
        {column(after, "to")}
      </div>
      {!compact && (before.length > limit || after.length > limit) && (
        <p className="m-more">
          Diagram shows up to {limit} neighbors on each side. All{" "}
          {before.length + after.length} appear in the connections below.
        </p>
      )}
    </div>
  );
}
