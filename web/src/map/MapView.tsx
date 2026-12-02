import { useTopics, topicProps } from "../topics/useTopics";
import { lazy, Suspense, useEffect, useState } from "react";
import { repo, useFile, type Index } from "../api";
import { leanHref } from "../lean/route";
import { Rich, type Links } from "../archive/Rich";
import {
  address as recordLink,
  verdicts,
  type Outline,
  type Catalog,
} from "../archive/model";
import { href, locate } from "../navigation";
import { Neighborhood } from "./Neighborhood";
import {
  address,
  anchorId,
  kinds,
  maps,
  relation,
  useMap,
  useRoute,
  type Edge,
  type MapData,
  type Marks,
} from "./model";
import "./map.css";

const WholeMap = lazy(() => import("./WholeMap"));
const authorTex =
  "https://github.com/mrubinst/alpoge-claude-rh-explained/blob/524b1d1d9d95a0e4b74055a0fff79d0b4d817edd/rh-outline.tex";
const leanRepo =
  "https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/";
const mathlib =
  "https://github.com/leanprover-community/mathlib4/blob/56a005855ea17e0b0958f73ec801ae140b0a1679/";
function sourceURL(
  locator: string,
  page: number | undefined,
  document: string,
) {
  const file = locator.match(
    /((?:grh\/src|Mathlib)\/[\w/.'-]+\.lean)[: ]+(\d+)(?:[–-](\d+))?/,
  );
  if (file)
    return (
      (file[1].startsWith("Mathlib/") ? mathlib : leanRepo) +
      file[1] +
      "#L" +
      file[2] +
      (file[3] ? "-L" + file[3] : "")
    );
  const line = locator.match(/rh-outline\.tex:(\d+)(?:[–-](\d+))?/);
  if (line) return authorTex + "#L" + line[1] + (line[2] ? "-L" + line[2] : "");
  if (page) return document + "#page=" + page;
  return undefined;
}
function SourceLinks({
  map,
  id,
  index,
  links,
  marks,
}: {
  map: MapData;
  id: string;
  index: Index;
  links: Links;
  marks: Marks;
}) {
  const key = anchorId(id);
  const mark = marks.pdf_marks.marks[key];
  const short = index.labels[key];
  const paper = short && locate(index, short, { label: key });
  const leanName = id.startsWith("lean:")
    ? links.outline.declarations[id.slice(5)]?.[1] || id.slice(5)
    : undefined;
  const declaration = leanName ? links.declarations[leanName] : undefined;
  const reference = id.startsWith("ref:")
    ? marks.bibliography[id.slice(4)]
    : undefined;
  return (
    <div className="m-sources">
      {paper && (
        <a href={href(paper)}>Short edition · {short.number || "passage"} ↗</a>
      )}
      {mark && (
        <>
          <a href={recordLink("notes", key)}>Outline annotation ↗</a>
          <a href={index.documents.outline + "#page=" + mark.boxes[0][0]}>
            Author’s outline · p. {mark.boxes[0][0]} ↗
          </a>
        </>
      )}
      {declaration && leanName && (
        <>
          <a
            href={leanHref(
              leanName,
              Number(declaration.url.match(/#L(\d+)/)?.[1]) || undefined,
            )}
          >
            Annotated Lean source →
          </a>
          <a href={declaration.url}>Pinned Lean declaration ↗</a>
        </>
      )}
      {reference && (
        <a
          href={index.documents.outline + "#nameddest=" + reference.destination}
        >
          Original reference · p. {reference.page} ↗
        </a>
      )}
      <a
        href={
          repo + "/blob/main/data/record/" + maps[map.kind].source + ".json"
        }
      >
        Graph data ↗
      </a>
    </div>
  );
}
function EdgeDetail({
  edge,
  other,
  map,
  links,
  document,
}: {
  edge: Edge;
  other: string;
  map: MapData;
  links: Links;
  document: string;
}) {
  const text = edge.reads_as || edge.how || edge.note;
  return (
    <details className="m-edge">
      <summary>
        <span>{map.title(other)}</span>
        <small>
          {relation(edge)}
          {edge.fidelity
            ? " · " + (verdicts[edge.fidelity] || edge.fidelity)
            : ""}
        </small>
      </summary>
      <div>
        {edge.label && <h4>{edge.label}</h4>}
        {text && (
          <p>
            <Rich text={text} links={links} />
          </p>
        )}
        {edge.why && edge.why !== text && (
          <p>
            <Rich text={edge.why} links={links} />
          </p>
        )}
        <p className="m-evidence-tag">
          {edge.from === edge.to ? (
            "Self-reference"
          ) : (
            <>
              {map.title(edge.from)} → {map.title(edge.to)}
            </>
          )}
          {edge.main !== undefined &&
            " · " + (edge.main ? "Main transfer" : "Contextual connection")}
          {edge.basis && " · " + edge.basis}
        </p>
        {!!edge.stated_in?.length && (
          <p className="m-line-links">
            Original TeX{" "}
            {edge.stated_in.map(([a, b], n) => (
              <span key={n}>
                {n > 0 ? ", " : ""}
                <a href={authorTex + "#L" + a + "-L" + b}>
                  lines {a}–{b}
                </a>
              </span>
            ))}
          </p>
        )}
        {!!edge.evidence?.length && (
          <ul className="m-citations">
            {edge.evidence.map((c, n) => {
              const url = sourceURL(
                c.locator,
                c.kind === "paper" ? c.page : undefined,
                document,
              );
              return (
                <li key={n}>
                  <small>{c.kind}</small>{" "}
                  {url ? (
                    <a href={url}>{c.locator}</a>
                  ) : (
                    <Rich text={c.locator} links={links} />
                  )}
                </li>
              );
            })}
          </ul>
        )}
        <a className="m-open" href={address(map.kind, other)}>
          Explore this neighbor →
        </a>
      </div>
    </details>
  );
}
function Selected({
  map,
  id,
  index,
  links,
  marks,
}: {
  map: MapData;
  id: string;
  index: Index;
  links: Links;
  marks: Marks;
}) {
  const [filter, setFilter] = useState("");
  const [whole, setWhole] = useState(false);
  const [otherMaps, setOtherMaps] = useState(false);
  const incoming = map.entering.get(id) || [],
    outgoing = map.leaving.get(id) || [];
  const options = [...new Set([...incoming, ...outgoing].map(relation))].sort();
  const stop = map.raw.route?.find((s) => s.anchor_id === id);
  const key = anchorId(id);
  const note =
    map.kind === "argument"
      ? "Arrows follow the contribution from one step to the next."
      : map.kind === "proof"
        ? "Arrows run from an input to the passage that draws on it."
        : "Arrows run from the supporting record to the object it addresses. Each formal comparison has its own verdict.";
  return (
    <section className="m-selected" aria-label="Selected map node">
      <header>
        <div className="m-kicker">
          {maps[map.kind].title} {stop ? " · Reading stop " + stop.n : ""}
        </div>
        <h2>{map.title(id)}</h2>
        <SourceLinks
          map={map}
          id={id}
          index={index}
          links={links}
          marks={marks}
        />
      </header>
      {stop && (
        <p className="m-statement">
          <Rich text={stop.statement} links={links} />
        </p>
      )}
      <div className="m-views" aria-label="Map scale">
        <button aria-pressed={!whole} onClick={() => setWhole(false)}>
          At this step
        </button>
        <button aria-pressed={whole} onClick={() => setWhole(true)}>
          Whole map
        </button>
      </div>
      {whole ? (
        <Suspense fallback={<p role="status">Opening the whole map…</p>}>
          <WholeMap map={map} id={id} onOpen={() => setWhole(false)} />
        </Suspense>
      ) : (
        <>
          <div className="m-diagram-head">
            <p>{note}</p>
            {!!options.length && (
              <label>
                Relation{" "}
                <select
                  value={filter}
                  onChange={(e) => setFilter(e.target.value)}
                >
                  <option value="">All</option>
                  {options.map((o) => (
                    <option key={o}>{o}</option>
                  ))}
                </select>
              </label>
            )}
          </div>
          <Neighborhood map={map} id={id} relationFilter={filter} />
        </>
      )}
      <div className="m-detail-grid">
        {(
          [
            ["Incoming", incoming, "from"],
            ["Outgoing", outgoing, "to"],
          ] as const
        ).map(([title, list, side]) => {
          const visible = list.filter((e) => !filter || relation(e) === filter);
          return (
            <section key={side}>
              <h3>
                {title} connections <small>{visible.length}</small>
              </h3>
              {visible.map((e) => (
                <EdgeDetail
                  key={e.id}
                  edge={e}
                  other={e[side]}
                  map={map}
                  links={links}
                  document={index.documents.outline}
                />
              ))}
              {!visible.length && (
                <p className="m-empty">
                  No {title.toLowerCase()} records
                  {filter ? " with this relation" : ""}.
                </p>
              )}
            </section>
          );
        })}
      </div>
      {marks.pdf_marks.marks[key] && (
        <details
          className="m-other"
          onToggle={(e) => setOtherMaps(e.currentTarget.open)}
        >
          <summary>Find this passage on another map</summary>
          {otherMaps && (
            <div className="m-swap">
              {kinds
                .filter((k) => k !== map.kind)
                .map((k) => (
                  <Alternate key={k} kind={k} node={key} />
                ))}
            </div>
          )}
        </details>
      )}
    </section>
  );
}
function Alternate({ kind, node }: { kind: keyof typeof maps; node: string }) {
  const chosen = kind === "evidence" ? "anchor:" + node : node;
  // Check ownership on demand, including paper anchors absent from the argument map.
  const { map } = useMap(kind);
  return map?.ids.has(chosen) ? (
    <a href={address(kind, chosen)}>{maps[kind].title}</a>
  ) : null;
}
export default function MapView({ onClose }: { onClose?: () => void }) {
  const topics = useTopics();
  const { kind, id } = useRoute();
  const { map, error } = useMap(kind);
  const [query, setQuery] = useState("");
  const [browse, setBrowse] = useState(false);
  const outline = useFile<Outline>("./data/record/outline.json");
  const catalogue = useFile<Catalog>("./data/declarations.json");
  const marks = useFile<Marks>("./data/original/anchors.json");
  const index = useFile<Index>("./data/reader.json");
  useEffect(() => {
    setQuery("");
    setBrowse(false);
  }, [kind]);
  useEffect(() => {
    setBrowse(false);
  }, [id]);
  const sourceError =
    error || outline?.error || catalogue?.error || marks?.error || index?.error;
  const visible =
    map &&
    [...map.ids]
      .filter((n) =>
        (map.title(n) + " " + n)
          .toLowerCase()
          .includes(query.trim().toLowerCase()),
      )
      .sort((a, b) => map.title(a).localeCompare(map.title(b)));
  const dataReady =
    map && index?.value && outline?.value && catalogue?.value && marks?.value;
  const known = map?.ids.has(id);
  return (
    <main className="m-page" id="map-main">
      <div className="m-top">
        <button
          onClick={
            onClose ||
            (() => {
              location.hash = "#/read/front";
            })
          }
        >
          ← Back to paper
        </button>
        <h1>Maps of the proof</h1>
      </div>
      <nav className="m-tabs" aria-label="Proof maps">
        {kinds.map((k) => (
          <a
            href={address(k)}
            key={k}
            aria-current={kind === k ? "page" : undefined}
          >
            {maps[k].title}
          </a>
        ))}
      </nav>
      <p className="m-intro">{maps[kind].description}</p>
      {sourceError ? (
        <p role="alert">{sourceError}</p>
      ) : !dataReady ? (
        <p role="status">Opening the map…</p>
      ) : (
        <div className="m-layout">
          <aside className={"m-index " + (browse ? "m-index-show" : "")}>
            <button
              className="m-toggle"
              aria-expanded={browse}
              onClick={() => setBrowse((v) => !v)}
            >
              {browse ? "Close node list" : "Find a node"} · {map.ids.size}
            </button>
            <div className="m-index-body">
              <label htmlFor="m-search">Find a node</label>
              <input
                id="m-search"
                type="search"
                value={query}
                placeholder="Search titles or identifiers"
                onChange={(e) => setQuery(e.target.value)}
              />
              <p className="m-count">
                {query
                  ? visible?.length + " results"
                  : map.ids.size +
                    " nodes · " +
                    map.raw.edges.length +
                    " " +
                    (kind === "evidence" ? "evidence records" : "connections")}
              </p>
              <ul>
                {visible?.map((n) => (
                  <li key={n}>
                    <a
                      {...topicProps(topics, kind, n)}
                      href={address(kind, n)}
                      aria-current={n === id ? "true" : undefined}
                      onClick={() => setBrowse(false)}
                    >
                      {map.title(n)}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          </aside>
          {!known ? (
            <section>
              <h2>Unknown node</h2>
              <p>
                This identifier has no record on this map.{" "}
                <a href={address(kind)}>Open its starting point</a>.
              </p>
            </section>
          ) : (
            <Selected
              key={kind + "/" + id}
              map={map}
              id={id}
              index={index.value!}
              marks={marks.value!}
              links={{
                outline: outline.value!,
                declarations: catalogue.value!,
              }}
            />
          )}
        </div>
      )}
    </main>
  );
}
