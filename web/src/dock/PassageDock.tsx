import { lazy, Suspense, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import {
  type Anchor,
  type Evidence,
  type Index,
  type Page,
  useFile,
  repo,
} from "../api";
import { address } from "../archive/model";
import { CertificateLinks } from "../certificates/CertificateLinks";
import { ComparisonLinks } from "../comparisons/ComparisonLinks";
import PrimerLink from "../guide/PrimerLink";
import { OutGlyph } from "../glyphs";
import { MapInset } from "../MapInset";
import { leanHref } from "../lean/route";
import { Prose } from "../lean/sourceParts";
import { landSelection } from "../family/selectionFlight";
import { fitWideMath } from "../mathFit";
import { pdfPage, resolveLinks, type Route } from "../navigation";
import { QuestionLinks } from "../questions/QuestionLinks";
import { topicFor, topicProps, useTopics } from "../topics/useTopics";
import {
  basisLabel,
  sourceBasis,
  forRecord,
  leanChoices,
  type ContextPage,
  type Entry,
  type LeanMatch,
} from "./context";
import {
  AlsoHere,
  DockSection,
  LiteratureSource,
  PassageAnnotation,
  human,
  relationPhrase,
} from "./Passage";
import "./dock.css";
const InlineLean = lazy(() => import("../lean/InlineLean"));

function formalScope(item: LeanMatch) {
  if (item.source === "outline")
    return item.basis === "exact"
      ? "In the linked original passage"
      : "Nearby in the original outline";
  if (item.basis !== "exact") return basisLabel[item.basis];
  if (item.role === "secondary") return "Cited in this annotation";
}

function Formal({
  matches,
  pinnedHost,
  subject,
}: {
  matches: LeanMatch[];
  pinnedHost: HTMLElement | null;
  subject: string;
}) {
  const [item, ...other] = matches;
  if (!item) return null;
  const scope = formalScope(item);
  const title = item.title || item.name;
  return (
    <section
      data-dock-layer="lean"
      className="dock-lean"
      aria-label="Formal source"
    >
      {title !== subject && (
        <h3 className="dock-formal-title" title={item.name}>{title}</h3>
      )}
      {scope && <p className="dock-scope">{scope}</p>}
      <Suspense fallback={<p role="status">Opening the pinned Lean source…</p>}>
        <InlineLean
          name={item.name}
          line={item.lines?.[0]}
          lines={item.lines}
          pinnedPath={item.path}
          pinnedHost={pinnedHost}
        />
      </Suspense>
      {other.length > 0 && (
        <ul className="dock-related-lean" aria-label="Other Lean declarations for this passage">
          {other.map((match) => (
            <li key={match.name} data-lean-declaration={match.name}>
              <a href={leanHref(match.name, match.lines?.[0])} title={match.name}>
                {match.title || match.name} <OutGlyph />
              </a>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

/** PaperCrumbs, from the math reader's RecordDock: distinguish a source location from its editorial comparison. */
function PaperPlaces({
  index,
  page,
  route,
  original,
}: {
  index: Index;
  page: Page;
  route: Route;
  original: Entry[];
}) {
  const exp = index.expansions.find((e) => e.id === page.id);
  const sec = index.sections.find((s) => s.id === route.section);
  const outlinePages = Array.from(new Map(original.map((item) => [item.page, item])).values());
  return (
    <DockSection title="Paper sources">
      <nav className="lean-crumbs" aria-label="Where the papers state this">
        <a
          href={
            exp
              ? pdfPage(index.documents.expansions, exp.page)
              : pdfPage(index.documents.short, sec?.pages)
          }
          target="_blank"
          rel="noopener"
        >
          {exp ? "Expansion" : "Short edition"} <OutGlyph />
        </a>
        {exp?.fullEditionPage && (
          <a
            href={pdfPage(index.documents.full, exp.fullEditionPage)}
            target="_blank"
            rel="noopener"
          >
            Full edition · p. {exp.fullEditionPage} <OutGlyph />
          </a>
        )}
        {outlinePages.map((item) => (
          <a
            href={pdfPage(index.documents.outline, item.page)}
            target="_blank"
            rel="noopener"
            key={item.id}
            title={sourceBasis(item)}
          >
            Author’s outline{item.page ? " · p. " + item.page : ""} <OutGlyph />
          </a>
        ))}
      </nav>
    </DockSection>
  );
}

type Props = {
  index: Index;
  route: Route;
  page: Page;
  group: Anchor;
  rows: Evidence[];
  current?: Evidence;
  preview?: boolean;
  shareLinks: ReactNode;
  onExpand(id: string): void;
  onRecord(id: string, anchor: string): void;
};
export function PassageDock({
  index,
  route,
  page,
  group,
  rows,
  current,
  preview,
  shareLinks,
  onExpand,
  onRecord,
}: Props) {
  const topics = useTopics();
  const [pinnedHost, setPinnedHost] = useState<HTMLDivElement | null>(null);
  const context = useFile<ContextPage>(
    "./data/context/" + encodeURIComponent(page.id) + ".json",
  )?.value?.anchors[route.anchor ?? ""];
  const scope = useRef<HTMLElement>(null);
  useLayoutEffect(() => {
    const root = scope.current;
    if (!root) return;
    resolveLinks(root, index);
    const cleanup = Array.from(
      root.querySelectorAll<HTMLElement>(
        ":scope > .dock-reading, :scope > .dock-connections > :is(.dock-graph, .dock-secondary)",
      ),
      fitWideMath,
    );
    return () => cleanup.forEach((dispose) => dispose());
  }, [index, page, current, context]);
  useLayoutEffect(() => {
    if (!preview && route.anchor)
      return landSelection(
        route.anchor,
        scope.current?.querySelector(".record-line strong") ??
          scope.current?.querySelector(".dock-subject") ??
          null,
      );
  }, [preview, route.anchor, route.record]);
  // Share the height between the complete graph and the readable code preview.
  // On short panes, the reader can scroll down to the graph.
  useLayoutEffect(() => {
    const root = scope.current;
    const host = root?.closest<HTMLElement>(".pane-scroll");
    const reading = root?.querySelector<HTMLElement>(".dock-reading");
    const graph = root?.querySelector<HTMLElement>(".dock-graph");
    if (!root || !host || !graph || !reading) return;
    const measure = () => {
      const available = host.clientHeight;
      if (!available) return;
      // In a wide Context pane, the graph and the Lean preview each have the full height.
      const beside = getComputedStyle(root).display === "grid";
      const readBounds = reading.getBoundingClientRect();
      const mapBounds = graph.getBoundingClientRect();
      // A graph note grows downwards without moving the card that revealed it.
      const captionHeight = graph.querySelector<HTMLElement>(".local-map__note")?.offsetHeight ?? 0;
      const mapHeight = mapBounds.height - captionHeight;
      const source = reading.querySelector<HTMLElement>(".inline-lean__source");
      const sourceHeight = source?.getBoundingClientRect().height ?? 0;
      const written = readBounds.height - sourceHeight;
      const gap = beside ? 0 : Math.max(0, mapBounds.top - readBounds.bottom);
      const canvas = graph.querySelector<HTMLElement>(".lg, .map-canvas");
      const controls = canvas ? mapHeight - canvas.offsetHeight : 0;
      const lineRoom = 4 * parseFloat(getComputedStyle(document.documentElement).fontSize);
      const sourceFloor = source ? lineRoom : 0;
      root.style.setProperty(
        "--dock-map-budget",
        Math.floor(available - controls - (beside ? 0 : written + gap + sourceFloor)) + "px",
      );
      const codeRoom = Math.floor(available - written - gap - (beside ? 0 : mapHeight));
      root.style.setProperty("--dock-source-height", codeRoom + "px");
      root.toggleAttribute("data-fitted-source", true);
    };
    const observer = new ResizeObserver(measure);
    observer.observe(host);
    observer.observe(reading);
    observer.observe(graph);
    measure();
    return () => {
      observer.disconnect();
      root.removeAttribute("data-fitted-source");
      root.style.removeProperty("--dock-source-height");
      root.style.removeProperty("--dock-map-budget");
    };
  }, []);
  const id = current?.id;
  const questionRecord =
    current?.kind === "notes"
      ? current.id
      : rows.find((row) => row.kind === "notes")?.id;
  const selected =
    id ??
    (group.expansions.length === 1
      ? group.expansions[0]
      : group.expansions.find((e) => e === route.expansion));
  const label = group.quote.match(/\\label\{([^}]+)\}/)?.[1] ?? route.label;
  const notes = forRecord(context?.notes, selected).filter(
    (item) => page.records[item.id],
  );
  const attachedExplanation = !current && group.expansions.length === 1
    ? index.expansions.find((item) => item.id === group.expansions[0] && item.explanationHtml)
    : undefined;
  const note = current ?? (!attachedExplanation && notes[0] ? page.records[notes[0].id] : undefined);
  const matches = leanChoices(rows, current, context?.lean, selected);
  const maps = forRecord(context?.maps, selected);
  const originalIds = new Set<string>();
  const originals = forRecord(context?.original, selected).filter((item) => {
    if (originalIds.has(item.id)) return false;
    originalIds.add(item.id);
    return true;
  });
  const sources = forRecord(context?.sources, selected);
  const literature = new Map(
    rows
      .filter((row) => row.kind === "literature_ties")
      .map((row) => [row.id, { row, basis: "exact" as Entry["basis"] }]),
  );
  for (const source of sources) {
    const row = page.records[source.id];
    if (row?.kind === "literature_ties" && !literature.has(row.id))
      literature.set(row.id, { row, basis: source.basis });
  }
  const externalSources = sources.filter(
    (item) => !page.records[item.id] && item.url?.startsWith("https://"),
  );
  const expansions = forRecord(context?.expansions, selected);
  const expandedIds = new Set([
    ...group.expansions,
    ...expansions.map((item) => item.id),
  ]);
  const attached = index.expansions.filter((item) => expandedIds.has(item.id));
  const comparison = (
    <ComparisonLinks
      owner={page.id}
      label={route.label}
      quote={current?.quote ?? group.quote}
    />
  );
  const originalLinks = originals.length > 0 && (
    <DockSection title="Notes on the author’s outline">
      <ul className="dock-list">
        {originals.map((item, i) => (
          <li key={item.id + i}>
            <a href={address("notes", item.id)}>
              {item.title || "Outline note · p. " + item.page}
            </a>
            <span>
              {sourceBasis(item)}
              {item.page ? " · p. " + item.page : ""}
            </span>
          </li>
        ))}
      </ul>
    </DockSection>
  );
  const places = (
    <PaperPlaces index={index} route={route} page={page} original={originals} />
  );
  const citations = (
    <>
      {Array.from(literature.values(), ({ row, basis }) => (
        <LiteratureSource
          key={row.id}
          row={row}
          basis={basis}
          full={row.id !== id}
        />
      ))}
      {sources
        .filter(
          (item) =>
            item.kind === "supplement" &&
            /^(paper\/calculations|data\/record\/calculations)\/[\w./-]+$/.test(
              item.id,
            ) &&
            !item.id.includes(".."),
        )
        .map((item) => (
          <p className="dock-computation" key={item.id}>
            <a
              href={repo + "/blob/main/" + item.id}
              target="_blank"
              rel="noopener"
            >
              {item.id.split("/").at(-1)} <OutGlyph />
            </a>{" "}
            <small>Related computation</small>
          </p>
        ))}
      {sources
        .filter(
          (item) =>
            item.kind === "full-edition" &&
            item.path === "paper/Rubinstein-full-edition.tex",
        )
        .map((item) => (
          <p className="dock-edition-source" key={item.id}>
            <a
              href={
                repo +
                "/blob/main/" +
                item.path +
                (item.lines?.length ? "#L" + item.lines.join("-L") : "")
              }
              target="_blank"
              rel="noopener"
            >
              Full-edition TeX
              {item.lines?.length ? " · L" + item.lines.join("–") : ""}{" "}
              <OutGlyph />
            </a>
          </p>
        ))}
      {externalSources
        .map((item, i) => (
          <p key={i}>
            <a href={item.url} target="_blank" rel="noopener">
              {item.kind === "lean"
                ? "Lean source · " + item.id
                : "Cited source"}{" "}
              <OutGlyph />
            </a>{" "}
            <small>{sourceBasis(item)}</small>
          </p>
        ))}
    </>
  );
  const tex = (
    <details className="source-quote">
      <summary>Exact TeX anchor</summary>
      <code>{current?.quote ?? group.quote}</code>
    </details>
  );
  const expansionLinks = attached.length > 0 && (
    <DockSection title="Expand this argument">
      <ul className="dock-list">
        {attached.map((item) => (
          <li key={item.id}>
            <button className="exp-link" onClick={() => onExpand(item.id)}>
              + {item.title}
            </button>
          </li>
        ))}
      </ul>
    </DockSection>
  );
  const map = (
    <div data-dock-layer="map" className="dock-graph">
      <MapInset
        index={index}
        section={route.section}
        label={label}
        owner={page.id}
        anchor={route.anchor}
        record={selected}
        maps={context ? maps : undefined}
      />
    </div>
  );
  const records = rows.filter((row) => row.kind === "ties");
  const assessed = (row: Evidence) => (
    <div key={row.id} className="dock-assessment">
      <div className="dock-heading">
        <strong>Lean comparison</strong>
        {row.verdict && (
          <span className="dock-relation" data-verdict={row.verdict}>
            {relationPhrase(row.verdict)}
          </span>
        )}
      </div>
      <div
        className="evidence-copy"
        dangerouslySetInnerHTML={{ __html: row.html }}
      />
    </div>
  );
  const formalRecord = page.records[matches[0]?.record ?? ""];
  const declaration = (current?.declaration ?? formalRecord?.declaration) as
    | (Evidence["declaration"] & { title?: string })
    | undefined;
  const subject =
    attachedExplanation?.title ||
    (current?.lean_name || (matches[0]?.basis === "exact" && matches[0]?.record)
      ? declaration?.title
      : undefined) ||
    originals.find(
      (item) => item.via === "authored-note-mapping" && item.basis === "exact",
    )?.title ||
    page.title;
  const lean = (
    <Formal key={id ?? route.anchor} matches={matches} pinnedHost={pinnedHost} subject={subject} />
  );
  const companionNotes = notes.filter(
    (item) => item.id !== note?.id && page.records[item.id]?.kind === "notes",
  );
  return (
    <article
      className="record passage-dock"
      data-record={id}
      ref={scope}
      {...topicProps(topics, "record", id)}
    >
      <div
        className="dock-reading pane__body"
        aria-label="Passage annotation and Lean source"
      >
        <div className="dock-copy">
          <h2 className="dock-subject">{subject}</h2>
          {attachedExplanation?.explanationHtml && (
            <div
              className="passage-annotation__text"
              dangerouslySetInnerHTML={{ __html: attachedExplanation.explanationHtml }}
            />
          )}
          {note?.html && (
            <PassageAnnotation
              row={note}
              topic={topicFor(topics, "record", note.id)?.name}
              basis={current ? "exact" : notes[0]?.basis}
            />
          )}
          {!note?.html && !attachedExplanation && matches[0]?.summary && (
            <p className="passage-annotation__text" data-dock-layer="annotation">
              <Prose value={matches[0].summary} />
            </p>
          )}
        </div>
        {lean}
      </div>
      <div className="dock-connections">
        {map}
        {current && (
          <QuestionLinks record={questionRecord} expansion={route.expansion} section={route.section} />
        )}
        {expansionLinks}
        <details className="dock-secondary dock-provenance" data-dock-layer="details">
          <summary>Extra details</summary>
          {matches.length > 0 && (
            <div className="dock-pinned-file" ref={setPinnedHost} />
          )}
          <CertificateLinks record={id} anchor={route.anchor} />
          <DockSection title="Sources and comparisons">
            <AlsoHere
              rows={rows}
              active={id}
              onPick={(other) => onRecord(other, route.anchor ?? "")}
            />
            {companionNotes.map((item) => (
              <details className="source-quote" key={item.id}>
                <summary>Related annotation · {basisLabel[item.basis]}</summary>
                <PassageAnnotation row={page.records[item.id]} />
              </details>
            ))}
            {(current?.verdict || current?.relation) && (
              <p className="dock-relation">
                {current.kind === "ties"
                  ? relationPhrase(current.verdict)
                  : "Relation to the cited work: " +
                    human(current.verdict || current.relation)}
              </p>
            )}
            {records.filter((row) => row.id !== id).map(assessed)}
            {citations}
            {comparison}
          </DockSection>
          <PrimerLink index={index} route={route} label={label} />
          {originalLinks}
          {places}
          {tex}
          {shareLinks}
        </details>
      </div>
    </article>
  );
}
