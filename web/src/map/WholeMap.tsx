import { useMemo, useState } from "react";
import { useTopics, topicFor } from "../topics/useTopics";
import { Rich } from "../archive/Rich";
import { useFile } from "../api";
import type { Outline, Catalog } from "../archive/model";
import { address, relation, type MapData } from "./model";
import { GraphCanvas } from "./GraphCanvas";
import type { SceneEdge } from "./scene";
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
  const [selected, setSelected] = useState(id),
    [all, setAll] = useState(false),
    [edge, setEdge] = useState<SceneEdge | null>(null),
    [query, setQuery] = useState("");
  const outline = useFile<Outline>("./data/record/outline.json")?.value;
  const declarations = useFile<Catalog>("./data/declarations.json")?.value;
  const model = useMemo(
    () => ({
      root: map.kind === "argument" ? "goal:rh" : id,
      nodes: [...map.ids].map((key) => ({
        id: key,
        title: map.title(key),
        tone: topicFor(topics, map.kind, key)?.tone,
      })),
      edges: map.raw.edges.map((e) => ({
        key: e.id,
        from: e.from,
        to: e.to,
        rel: relation(e),
        text: relation(e),
        arrow: true,
        reads: e.reads_as || e.how || e.note || e.why || relation(e),
        dashed: [
          "connection",
          "illustration",
          "illustrates",
          "orientation",
          "heuristic context",
        ].includes(relation(e)),
      })),
    }),
    [topics, map, id],
  );
  const pick = (key: string) => {
    setSelected(key);
    setEdge(null);
    setQuery("");
  };
  const matches = query.trim()
    ? model.nodes
        .filter((n) =>
          (n.id + " " + n.title)
            .toLowerCase()
            .includes(query.trim().toLowerCase()),
        )
        .slice(0, 10)
    : [];
  return (
    <section className="m-whole">
      <div className="m-whole-controls">
        <label>
          Find on this map{" "}
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </label>
        <label>
          <input
            type="checkbox"
            checked={all}
            onChange={(e) => setAll(e.target.checked)}
          />{" "}
          All connections
        </label>
      </div>
      {query && (
        <div className="dm-results">
          {matches.length
            ? matches.map((n) => (
                <button key={n.id} onClick={() => pick(n.id)}>
                  {n.title}
                </button>
              ))
            : "No matching records."}
        </div>
      )}
      <p>
        Showing {all ? model.edges.length : "the selected record’s"}{" "}
        connections. Drag to move, or fit the whole graph.
      </p>
      <GraphCanvas
        model={model}
        selected={selected}
        all={all}
        onSelect={pick}
        onEdge={setEdge}
      />
      {edge && (
        <aside className="dm-trace" aria-label="Selected connection">
          <strong>
            {map.title(edge.from)} → {map.title(edge.to)}
          </strong>
          <p>
            {outline && declarations ? (
              <Rich text={edge.reads} links={{ outline, declarations }} />
            ) : (
              edge.text
            )}
          </p>
        </aside>
      )}
      <p className="m-over-caption" aria-live="polite">
        {map.title(selected)} · {(map.entering.get(selected) || []).length}{" "}
        incoming · {(map.leaving.get(selected) || []).length} outgoing ·{" "}
        <a href={address(map.kind, selected)} onClick={onOpen}>
          Open selected step →
        </a>
      </p>
    </section>
  );
}
