import { useTopics, topicProps } from "../topics/useTopics";
import { useMemo, useState } from "react";
import { address, maps, type MapData } from "./model";
import { reduceCrossings, type Adjacency } from "./order";

type Point = { x: number; y: number };
function layout(map: MapData) {
  // As in the Library's unfoldable argument tree, discover each result once even
  // when it occurs on several branches. Distance here counts links either way.
  const start: string = maps[map.kind].start;
  const distance = new Map([[start, 0]]),
    queue = [start];
  for (let i = 0; i < queue.length; i++) {
    const id = queue[i];
    const peers = [
      ...(map.entering.get(id) || []).map((e) => e.from),
      ...(map.leaving.get(id) || []).map((e) => e.to),
    ];
    for (const peer of peers)
      if (!distance.has(peer)) {
        queue.push(peer);
        distance.set(peer, distance.get(id)! + 1);
      }
  }
  const outside = Math.max(...distance.values()) + 1;
  const seed: string[][] = [];
  for (const id of map.ids) (seed[distance.get(id) ?? outside] ??= []).push(id);
  const up: Adjacency = new Map(),
    down: Adjacency = new Map();
  for (const e of map.raw.edges) {
    const a = distance.get(e.from) ?? outside,
      b = distance.get(e.to) ?? outside;
    if (Math.abs(a - b) !== 1) continue;
    const left = a < b ? e.from : e.to,
      right = a < b ? e.to : e.from;
    const row = down.get(left) ?? [];
    row.push({ id: right, w: 1 });
    down.set(left, row);
    const col = up.get(right) ?? [];
    col.push({ id: left, w: 1 });
    up.set(right, col);
  }
  // Use the same two-way barycenter and transposition sweeps as the full essay map.
  const { layers } = reduceCrossings(seed, up, down, 6);
  const coordinates = new Map<string, Point>();
  const labels: { x: number; name: string }[] = [];
  let x = 18;
  layers.forEach((ids, depth) => {
    const columns = Math.ceil(ids.length / 15);
    const rows = Math.ceil(ids.length / columns);
    labels.push({ x, name: depth === outside ? "Other" : String(depth) });
    ids.forEach((id, i) => {
      const col = Math.floor(i / rows),
        row = i % rows;
      coordinates.set(id, {
        x: x + col * 15,
        y: 154 + (row - (rows - 1) / 2) * 16.5,
      });
    });
    x += columns * 15 + 25;
  });
  return { coordinates, width: x, labels };
}
export default function WholeMap({
  map,
  id,
  onOpen,
}: {
  map: MapData;
  id: string;
  onOpen: () => void;
}) {
  const topics = useTopics();
  const display = useMemo(() => layout(map), [map]);
  const [hover, setHover] = useState("");
  const [scale, setScale] = useState(1);
  const [all, setAll] = useState(false);
  const chosen = hover || id;
  const related = new Set([chosen]);
  const links = map.raw.edges.filter((e) => {
    if (e.from === chosen || e.to === chosen) {
      related.add(e.from);
      related.add(e.to);
      return true;
    }
    return all;
  });
  return (
    <section className="m-whole">
      <div className="m-whole-controls">
        <label>
          <input
            type="checkbox"
            checked={all}
            onChange={(e) => setAll(e.target.checked)}
          />{" "}
          All connections
        </label>
        <label>
          Zoom{" "}
          <select
            value={scale}
            onChange={(e) => setScale(Number(e.target.value))}
          >
            {[1, 1.5, 2, 3].map((k) => (
              <option key={k} value={k}>
                {k}×
              </option>
            ))}
          </select>
        </label>
      </div>
      <p>
        Each dot is a record. The columns count links from{" "}
        {map.title(maps[map.kind].start)} in either direction. Select a dot to
        open its connections.
      </p>
      <div
        className="m-viewport"
        tabIndex={0}
        aria-label="Scrollable whole map"
      >
        <svg
          style={{ width: `max(100%, ${scale * display.width}px)` }}
          viewBox={`0 0 ${display.width} 304`}
          role="group"
          aria-label={map.ids.size + " map nodes"}
        >
          {display.labels.map((l) => (
            <text
              key={l.name}
              x={l.x}
              y="16"
              className="m-band-label"
              textAnchor="middle"
            >
              {l.name}
            </text>
          ))}
          {links.map((e) => {
            const a = display.coordinates.get(e.from)!,
              b = display.coordinates.get(e.to)!;
            return (
              <line
                key={e.id}
                x1={a.x}
                y1={a.y}
                x2={b.x}
                y2={b.y}
                className={
                  e.from === chosen || e.to === chosen
                    ? "m-over-edge m-lit"
                    : "m-over-edge"
                }
              />
            );
          })}
          {[...display.coordinates].map(([key, p]) => (
            <a
              href={address(map.kind, key)}
              key={key}
              aria-label={map.title(key)}
              onClick={onOpen}
              onMouseEnter={() => setHover(key)}
              onMouseLeave={() => setHover("")}
              onFocus={() => setHover(key)}
              onBlur={() => setHover("")}
            >
              <title>{map.title(key)}</title>
              <circle
                {...topicProps(topics, map.kind, key)}
                cx={p.x}
                cy={p.y}
                r={key === chosen ? 5.8 : 4.5}
                className={
                  "m-dot" +
                  (key === chosen
                    ? " selected"
                    : related.has(key)
                      ? " near"
                      : "")
                }
              />
            </a>
          ))}
        </svg>
      </div>
      <p className="m-over-caption" aria-live="polite">
        {map.title(chosen)} · {(map.entering.get(chosen) || []).length} incoming
        · {(map.leaving.get(chosen) || []).length} outgoing
      </p>
    </section>
  );
}
