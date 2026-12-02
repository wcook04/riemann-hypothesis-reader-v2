import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useTopics, topicFor } from "../topics/useTopics";
import { Rich } from "../archive/Rich";
import { useFile } from "../api";
import type { Outline, Catalog } from "../archive/model";
import { LocalGraph, graphModel, shownRows } from "./LocalGraph";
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
  const model = useMemo(() => graphModel(nodes, edges, active), [nodes, edges, active]);
  // Every sentence the caption can show, one per card a pointer or the keyboard can reach. They
  // are laid in one cell (after the essay reader's dock caption, frontier-essay-reader
  // read/Pane.tsx and read.css .dock__explain), so the caption is as tall as the longest of them,
  // up to a few lines, whichever card is pointed at. Its height never changes on hover, so the
  // dock never takes height from the drawing and the card stays under a stationary pointer.
  const lines = useMemo(() => {
    const seen = new Set<string>();
    return shownRows(model)
      .filter((row) => row.why !== row.node.title)
      .filter((row) => {
        const key = row.node.id + "\u0000" + row.why;
        return !seen.has(key) && (seen.add(key), true);
      });
  }, [model]);
  // A sentence stays a moment after the pointer leaves its card, and while the pointer or the
  // keyboard is in the caption, so a long one can be scrolled and its links followed.
  const held = useRef(false);
  const timer = useRef(0);
  const say = useCallback(
    (next: { id: string; title: string; text: string } | null) => {
      window.clearTimeout(timer.current);
      if (next) setNote(next);
      else
        timer.current = window.setTimeout(() => {
          if (!held.current) setNote(null);
        }, 320);
    },
    [],
  );
  useEffect(() => () => window.clearTimeout(timer.current), []);
  const hush = () => {
    window.clearTimeout(timer.current);
    held.current = false;
    setNote(null);
  };
  const rich = (text: string) =>
    outline && declarations ? (
      <Rich text={text} links={{ outline, declarations }} />
    ) : (
      text
    );
  const caption = lines.find((row) => row.node.id === note?.id && row.why === note?.text);
  const openStep = (key: string) => {
    setPicked(id);
    hush();
    window.location.hash = address(map.kind, key);
  };
  const jump = (key: string) => {
    if (compact && key !== active) {
      hush();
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
        model={model}
        home={[id]}
        moreHref={address(map.kind, active)}
        onOpen={jump}
        onHeight={size}
        onNote={say}
        renderNote={rich}
      />
      {lines.length > 0 && (
        <div
          className="local-map__note"
          aria-live="polite"
          onPointerEnter={() => {
            held.current = true;
            window.clearTimeout(timer.current);
          }}
          onPointerLeave={() => {
            held.current = false;
            say(null);
          }}
          onFocus={() => {
            held.current = true;
            window.clearTimeout(timer.current);
          }}
          onBlur={(event) => {
            if (event.currentTarget.contains(event.relatedTarget as Node))
              return;
            held.current = false;
            say(null);
          }}
        >
          <p className="local-map__rest" data-on={caption ? undefined : ""}>
            Point at or focus a card to read how it connects to{" "}
            <strong>{model.center?.title ?? "this step"}</strong>.
          </p>
          {lines.map((row) => (
            <p
              key={row.node.id + "\u0000" + row.why}
              data-on={row === caption ? "" : undefined}
              aria-hidden={row === caption ? undefined : true}
              tabIndex={row === caption ? 0 : undefined}
            >
              <strong>
                {row.node.title}
                {/[.?!]$/.test(row.node.title) ? "" : "."}
              </strong>{" "}
              {rich(row.why)}
            </p>
          ))}
        </div>
      )}
      {compact && (
        <div className="local-map__links">
          {picked !== id && (
            <button
              onClick={() => {
                setPicked(id);
                hush();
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
