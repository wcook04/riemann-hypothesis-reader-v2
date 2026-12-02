import { useCallback, useMemo, useState } from "react";
import { useTopics, topicFor } from "../topics/useTopics";
import { Rich } from "../archive/Rich";
import { useFile } from "../api";
import type { Outline, Catalog } from "../archive/model";
import { LocalGraph } from "./LocalGraph";
import { address, relation, type MapData } from "./model";
import "./map.css";
import "./graph-cards.css";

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
  const [frame, setFrame] = useState({ height: 0, minimum: 0 });
  const size = useCallback((height: number, minimum?: number) => {
    setFrame((before) => {
      const floor = minimum ?? before.minimum;
      if (before.height === height && before.minimum === floor) return before;
      return { height, minimum: floor };
    });
  }, []);
  const [picked, setPicked] = useState(id),
    [note, setNote] = useState<{
      id: string;
      title: string;
      text: string;
    } | null>(null);
  const active = compact ? picked : id;
  const topics = useTopics();
  const outline = useFile<Outline>("./data/record/outline.json")?.value;
  const declarations = useFile<Catalog>("./data/declarations.json")?.value;
  const edges = useMemo(
    () =>
      [
        ...(map.entering.get(active) || []),
        ...(map.leaving.get(active) || []),
      ].filter((e) => !relationFilter || relation(e) === relationFilter),
    [map, active, relationFilter],
  );
  const nodes = useMemo(
    () =>
      [...new Set([active, ...edges.flatMap((e) => [e.from, e.to])])].map(
        (key) => ({
          id: key,
          title: map.title(key),
          text: map.title(key),
          tone: topicFor(topics, map.kind, key)?.tone,
        }),
      ),
    [active, edges, map, topics],
  );
  const openStep = (key: string) => {
    setPicked(id);
    setNote(null);
    window.location.hash = address(map.kind, key);
  };
  const jump = (key: string) => {
    if (compact && key !== active) {
      setNote(null);
      setPicked(key);
    } else openStep(key);
  };
  return (
    <div
      className={"local-map" + (compact ? " local-map--margin" : "")}
      style={
        {
          "--passage-map-height": frame.height + "px",
          "--passage-map-minimum": frame.minimum + "px",
        } as React.CSSProperties
      }
    >
      <LocalGraph
        subject={active}
        nodes={nodes}
        edges={edges}
        home={[id]}
        moreHref={address(map.kind, active)}
        onOpen={jump}
        onHeight={size}
        onNote={setNote}
        renderNote={(text) =>
          outline && declarations ? (
            <Rich text={text} links={{ outline, declarations }} />
          ) : (
            text
          )
        }
      />
      {note && note.text !== note.title && outline && declarations && (
        <p className="local-map__note" aria-live="polite">
          <Rich text={note.text} links={{ outline, declarations }} />
        </p>
      )}
      {compact && (
        <div className="local-map__links">
          {picked !== id && (
            <button
              onClick={() => {
                setPicked(id);
                setNote(null);
              }}
            >
              ← Back to passage
            </button>
          )}
          <a
            href={address(map.kind, active)}
            onClick={(event) => {
              if (
                event.metaKey ||
                event.ctrlKey ||
                event.shiftKey ||
                event.altKey ||
                event.button !== 0
              )
                return;
              event.preventDefault();
              openStep(active);
            }}
          >
            Explore this step →
          </a>
        </div>
      )}
    </div>
  );
}
