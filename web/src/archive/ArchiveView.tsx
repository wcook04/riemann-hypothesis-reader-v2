import { useEffect, useMemo, useRef, useState } from "react";
import { useFile, repo, statusUrl } from "../api";
import {
  address,
  labels,
  originalPlace,
  routeFrom,
  verdicts,
  type Catalog,
  type Citation,
  type Collection,
  type Edge,
  type Graph,
  type Listing,
  type Note,
  type Outline,
  type Result,
} from "./model";
import {
  CitationLocator,
  Rich,
  leanUrl,
  type Links,
  type Calculations,
} from "./Rich";
import { Neighborhood } from "./Neighborhood";
import { useTopics, topicFor, topicProps } from "../topics/useTopics";
import "./archive.css";

const sections: Collection[] = ["notes", "comparisons", "argument"];
const explanation = {
  notes:
    "Read the explanations and questions beside passages in Rubinstein’s 49-page outline.",
  comparisons:
    "Compare statements in the author’s outline, the full editorial edition and the pinned Lean source.",
  argument:
    "Follow the 30-stop reading route or trace which results a statement uses and which later steps use it.",
};
function Pdf({ outline, page }: { outline: Outline; page?: number }) {
  return (
    <a href={outline.paper.pdf.url + (page ? "#page=" + page : "")}>
      Author’s outline{page ? " · p. " + page : ""} ↗
    </a>
  );
}
function localFile(path: string) {
  return (
    repo + "/blob/main/" + path.split("/").map(encodeURIComponent).join("/")
  );
}
function CitationLinks({ label, files }: { label: string; files?: string[] }) {
  if (!files?.length) return null;
  return (
    <div className="archive-cite-links">
      <strong>{label}</strong>{" "}
      {files.map((path, i) => (
        <span key={path}>
          {i > 0 ? ", " : ""}
          <a href={localFile(path)}>{path.split("/").at(-1)}</a>
        </span>
      ))}
    </div>
  );
}
function Citations({
  citations,
  links,
}: {
  citations: Citation[];
  links: Links;
}) {
  return (
    <details>
      <summary>Sources ({citations.length})</summary>
      <ul>
        {citations.map((e, i) => {
          const record = links.calculations?.[e.locator];
          const urls = record?.urls ?? [];
          // Keep each external address once, beneath the locator that identifies the passage.
          const text = urls
            .reduce((words, url) => words.replaceAll(url, ""), e.locator)
            .replace(/\s+\./g, ".")
            .trim();
          return (
            <li key={i}>
              <CitationLocator text={text} links={links} />
              {urls.length > 0 && (
                <div className="archive-cite-links">
                  <strong>Cited sources</strong>{" "}
                  {urls.map((url, n) => (
                    <span key={url}>
                      {n > 0 ? ", " : ""}
                      <a href={url}>
                        {new URL(url).hostname}
                        {urls.length > 1 ? " (" + (n + 1) + ")" : ""}
                      </a>
                    </span>
                  ))}
                </div>
              )}
              <CitationLinks label="Cited files" files={record?.files} />
              <CitationLinks
                label="Related computations"
                files={record?.related_files}
              />
              {!!record?.archive_only.length && (
                <small className="archive-availability">
                  Cited in the earlier review archive:{" "}
                  {record.archive_only.join(", ")}.
                </small>
              )}
            </li>
          );
        })}
      </ul>
    </details>
  );
}
function NotePanel({ note, links }: { note: Note; links: Links }) {
  const names = (note.lean_ids || []).map(
    (key) => links.outline.declarations[key]?.[1] || key,
  );
  return (
    <>
      <p>
        <Rich text={note.note} links={links} />
      </p>
      {!!note.questions?.length && (
        <section>
          <h3>Questions about this passage</h3>
          {note.questions.map((q) => (
            <details key={q.id} data-question={q.id}>
              <summary>
                <Rich text={q.question} links={links} />
              </summary>
              <p>
                <Rich text={q.answer} links={links} />
              </p>
              <a
                className="archive-question-link"
                href={address("notes", note.anchor_id, q.id)}
              >
                Link to this answer
              </a>
              {!!q.evidence?.length && (
                <Citations citations={q.evidence} links={links} />
              )}
            </details>
          ))}
        </section>
      )}
      {!!note.connects?.length && (
        <details>
          <summary>Related passages ({note.connects.length})</summary>
          <ul>
            {note.connects.map((c, i) => (
              <li key={i}>
                <a href={address("notes", c.anchor_id)}>
                  {originalPlace(links.outline, c.anchor_id).title}
                </a>{" "}
                — <Rich text={c.how} links={links} />
              </li>
            ))}
          </ul>
        </details>
      )}
      {!!names.length && (
        <details>
          <summary>Lean declarations ({names.length})</summary>
          <ul>
            {names.map((name) => (
              <li key={name}>
                <a href={leanUrl(name, links)}>
                  {links.declarations[name]?.title || name}
                </a>
              </li>
            ))}
          </ul>
        </details>
      )}
      {!!note.evidence?.length && (
        <Citations citations={note.evidence} links={links} />
      )}
    </>
  );
}
function ResultPanel({ result, links }: { result: Result; links: Links }) {
  return (
    <>
      <p className="archive-meta">
        Wording in the full edition · {result.wording.replaceAll("_", " ")}
      </p>
      <details>
        <summary>Passages compared</summary>
        <h4>Author’s outline</h4>
        <pre>{result.original_quote}</pre>
        <h4>Full editorial edition</h4>
        <pre>{result.adapted_quote}</pre>
        <a
          href={
            repo +
            "/blob/main/paper/Rubinstein-full-edition.tex#L" +
            result.adapted_tex_lines.join("-L")
          }
        >
          Full-edition TeX, lines {result.adapted_tex_lines.join("–")} ↗
        </a>
      </details>
      <h3>Lean comparisons</h3>
      {!result.comparisons.length && (
        <p>The editors recorded no Lean comparison for this result.</p>
      )}
      {result.comparisons.map((c, i) => (
        <section className="archive-comparison" key={i}>
          <h4>{verdicts[c.verdict] || c.verdict}</h4>
          <code>
            {leanUrl(c.lean.name, links) ? (
              <a href={leanUrl(c.lean.name, links)}>{c.lean.name}</a>
            ) : (
              c.lean.name
            )}
          </code>
          {links.declarations[c.lean.name]?.url && (
            <p>
              <a
                href={links.declarations[c.lean.name].url}
                target="_blank"
                rel="noopener"
              >
                Pinned source ↗
              </a>
            </p>
          )}
          <p>
            <Rich text={c.note} links={links} />
          </p>
        </section>
      ))}
    </>
  );
}
function EdgeGroup({
  edges,
  input,
  links,
}: {
  edges: Edge[];
  input: boolean;
  links: Links;
}) {
  if (!edges.length) return null;
  return (
    <section>
      <h3>{input ? "This result draws on" : "This result supplies"}</h3>
      <ul className="archive-edges">
        {edges.map((e) => {
          const other = input ? e.from : e.to;
          return (
            <li key={e.id}>
              <a href={address("argument", other)}>
                {originalPlace(links.outline, other).title}
              </a>
              <p>
                <Rich text={e.reads_as || e.label} links={links} />
              </p>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
function GraphPanel({
  graph,
  id,
  links,
}: {
  graph: Graph;
  id: string;
  links: Links;
}) {
  const pos = graph.route.findIndex((s) => s.anchor_id === id),
    stop = graph.route[pos];
  return (
    <>
      <Neighborhood
        graph={graph}
        id={id}
        outline={links.outline}
        topics={links.topics}
      />
      {stop && (
        <>
          <p className="archive-meta">
            Reading route · stop {stop.n} of {graph.route.length}
          </p>
          <p>
            <Rich text={stop.statement} links={links} />
          </p>
          <p>
            <Rich text={stop.explanation} links={links} />
          </p>
          <p>
            <Rich text={stop.why_needed} links={links} />
          </p>
          <nav className="archive-walk" aria-label="Reading route">
            {pos > 0 && (
              <a href={address("argument", graph.route[pos - 1].anchor_id)}>
                ← Previous stop
              </a>
            )}
            {pos + 1 < graph.route.length && (
              <a href={address("argument", graph.route[pos + 1].anchor_id)}>
                Next stop →
              </a>
            )}
          </nav>
        </>
      )}
      <EdgeGroup
        edges={graph.edges.filter((e) => e.to === id)}
        input
        links={links}
      />
      <EdgeGroup
        edges={graph.edges.filter((e) => e.from === id)}
        input={false}
        links={links}
      />
    </>
  );
}
export default function ArchiveView({ onClose }: { onClose: () => void }) {
  const topics = useTopics();
  const [route, setRoute] = useState(() => routeFrom(location.hash));
  const [query, setQuery] = useState("");
  const selectedRef = useRef<HTMLElement>(null);
  useEffect(() => {
    const changed = () => setRoute(routeFrom(location.hash));
    window.addEventListener("hashchange", changed);
    return () => window.removeEventListener("hashchange", changed);
  }, []);
  useEffect(() => setQuery(""), [route.kind]);
  const base = "./data/record/";
  const outline = useFile<Outline>(base + "outline.json");
  const declarations = useFile<Catalog>("./data/declarations.json");
  const coordinates = useFile<{
    pdf_marks: { marks: Record<string, { boxes: number[][] }> };
  }>("./data/original/anchors.json");
  const calculations = useFile<Calculations>(
    route.kind === "notes" ? base + "calculation-index.json" : undefined,
  );
  const notes = useFile<{ annotations: Note[] }>(
    route.kind === "notes" ? base + "annotations.json" : undefined,
  );
  const results = useFile<{ results: Result[] }>(
    route.kind === "comparisons" ? base + "result-comparisons.json" : undefined,
  );
  const graph = useFile<Graph>(
    route.kind === "argument" ? base + "argument-graph.json" : undefined,
  );
  const data =
    route.kind === "notes"
      ? notes
      : route.kind === "comparisons"
        ? results
        : graph;
  const rows = useMemo<Listing[]>(() => {
    const o = outline?.value;
    if (!o) return [];
    if (route.kind === "notes")
      return (notes?.value?.annotations || [])
        .map((n) => {
          const { title } = originalPlace(o, n.anchor_id);
          const page =
            coordinates?.value?.pdf_marks.marks[n.anchor_id]?.boxes[0]?.[0] ??
            n.evidence?.find((e) => e.page)?.page;
          return {
            id: n.anchor_id,
            title,
            place: page ? "p. " + page : "",
            search: [
              title,
              n.note,
              ...(n.questions || []).flatMap((q) => [q.question, q.answer]),
            ]
              .join(" ")
              .toLowerCase(),
          };
        })
        .sort((a, b) => Number(a.place.slice(3)) - Number(b.place.slice(3)));
    if (route.kind === "comparisons")
      return (results?.value?.results || []).map((r) => {
        const name = originalPlace(o, r.anchor_id).title;
        const title =
          name !== r.anchor_id && name !== r.title
            ? r.title + " · " + name
            : r.title;
        return {
          id: r.result_id,
          title,
          place: "p. " + r.original_pdf_page,
          search: [
            title,
            r.anchor_id,
            r.wording,
            ...r.comparisons.flatMap((c) => [c.lean.name, c.note, c.verdict]),
          ]
            .join(" ")
            .toLowerCase(),
        };
      });
    const g = graph?.value;
    if (!g) return [];
    const stops = new Map(g.route.map((s) => [s.anchor_id, s]));
    return [
      ...g.route.map((s) => s.anchor_id),
      ...g.nodes.filter((n) => !stops.has(n.id)).map((n) => n.id),
    ].map((id) => {
      const stop = stops.get(id);
      const title = originalPlace(o, id).title;
      return {
        id,
        title,
        place: stop ? "Stop " + stop.n : "",
        search: [title, id, stop?.explanation].join(" ").toLowerCase(),
      };
    });
  }, [route.kind, outline, notes, results, graph, coordinates]);
  const visible = useMemo(
    () => rows.filter((row) => row.search.includes(query.trim().toLowerCase())),
    [rows, query],
  );
  const initial =
    rows.find((r) => r.id === route.id) || (!route.id ? visible[0] : undefined);
  const id = initial?.id;
  const topicGroup =
    route.kind === "notes"
      ? "anchor"
      : route.kind === "comparisons"
        ? "comparison"
        : "argument";
  const activeTopic = topicFor(topics, topicGroup, id);
  const ready = !!(data?.value && outline?.value && declarations?.value);
  useEffect(() => {
    if (!ready || !route.id) return;
    const item = selectedRef.current;
    if (route.question && item) {
      const question = [
        ...item.querySelectorAll<HTMLDetailsElement>("details[data-question]"),
      ].find((d) => d.dataset.question === route.question);
      if (question) {
        question.open = true;
        question.scrollIntoView({ block: "start" });
        question.querySelector("summary")?.focus({ preventScroll: true });
        return;
      }
    }
    if (matchMedia("(max-width: 780px)").matches)
      item?.scrollIntoView({ block: "start" });
  }, [route.id, route.kind, route.question, ready]);
  const links =
    outline?.value && declarations?.value
      ? {
          outline: outline.value,
          declarations: declarations.value,
          calculations: calculations?.value,
          topics,
        }
      : undefined;
  const result = results?.value?.results.find((r) => r.result_id === id);
  const note = notes?.value?.annotations.find((n) => n.anchor_id === id);
  const page =
    links &&
    id &&
    (result?.original_pdf_page ||
      coordinates?.value?.pdf_marks.marks[id]?.boxes[0]?.[0] ||
      note?.evidence?.find((e) => e.page)?.page ||
      originalPlace(links.outline, id).page);
  const failure = [outline?.error, declarations?.error, data?.error].find(
    Boolean,
  );
  return (
    <main className="archive" id="main">
      <button className="archive-back" onClick={onClose}>
        ← Return to the short edition
      </button>
      <h1>Full record</h1>
      <nav className="archive-tabs" aria-label="Full record collections">
        {sections.map((k) => (
          <a
            key={k}
            aria-current={k === route.kind ? "page" : undefined}
            href={address(k)}
          >
            {labels[k]}
          </a>
        ))}
      </nav>
      <p className="archive-description">
        {explanation[route.kind]}{" "}
        <a href={statusUrl}>Current verification results</a>
      </p>
      {!ready ? (
        <p role="status">{failure || "Opening the record…"}</p>
      ) : (
        <div className="archive-grid">
          <aside className="archive-rail" aria-label="Record index">
            <label className="archive-search">
              Search {labels[route.kind].toLowerCase()}
              <input
                type="search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder={
                  route.kind === "notes" ? "Term or question" : "Title or topic"
                }
              />
            </label>
            <p className="archive-count" aria-live="polite">
              {visible.length} {visible.length === 1 ? "entry" : "entries"}
            </p>
            <ul className="archive-index">
              {visible.map((r) => (
                <li key={r.id}>
                  <a
                    {...topicProps(topics, topicGroup, r.id)}
                    href={address(route.kind, r.id)}
                    aria-current={id === r.id ? "true" : undefined}
                  >
                    <span>{r.title}</span>
                    {r.place && <small>{r.place}</small>}
                  </a>
                </li>
              ))}
            </ul>
          </aside>
          <article
            className="archive-detail"
            aria-live="polite"
            ref={selectedRef}
          >
            {initial && links ? (
              <>
                <h2>{initial.title}</h2>
                {activeTopic && (
                  <p
                    className="archive-topic"
                    {...topicProps(topics, topicGroup, id)}
                  >
                    {activeTopic.name}
                  </p>
                )}
                {page && <Pdf outline={links.outline} page={page} />}
                {note && <NotePanel note={note} links={links} />}
                {result && <ResultPanel result={result} links={links} />}
                {graph?.value && id && (
                  <GraphPanel graph={graph.value} id={id} links={links} />
                )}
              </>
            ) : (
              <p>
                {route.id
                  ? "This record address was not found. Select another entry."
                  : "No matching entries."}
              </p>
            )}
          </article>
        </div>
      )}
    </main>
  );
}
