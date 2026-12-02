import { useLayoutEffect, useRef, useState } from "react";
import type { Anchor, Evidence, Index, Page } from "./api";
import { repo, statusUrl } from "./api";
import { href, pdfPage, resolveLinks, type Route } from "./navigation";
import { fitWideMath } from "./mathFit";
import { OutGlyph } from "./glyphs";
import { topicFor, topicProps, useTopics } from "./topics/useTopics";
import { QuestionLinks } from "./questions/QuestionLinks";
import { leanHref } from "./lean/route";
import { CertificateLinks } from "./certificates/CertificateLinks";
import { ComparisonLinks } from "./comparisons/ComparisonLinks";
import PrimerLink from "./guide/PrimerLink";
import { landSelection } from "./family/selectionFlight";
import { MapInset } from "./MapInset";

export const kindName = {
  notes: "Margin note",
  ties: "Lean comparison",
  literature_ties: "Literature comparison",
};
const human = (s?: string) => s?.replaceAll("_", " ");
function Html({ html }: { html?: string }) {
  return html ? (
    <div className="evidence-copy" dangerouslySetInnerHTML={{ __html: html }} />
  ) : null;
}
function LiteratureSource({ row }: { row: Evidence }) {
  const links = [...(row.sources ?? [])];
  if (row.source_url && !links.some((source) => source.url === row.source_url))
    links.unshift({ label: "Primary source", url: row.source_url });
  const check =
    row.source_status &&
    {
      confirmed: "Locator confirmed",
      partial: "Partly verified",
      pending: "Locator awaiting confirmation",
    }[row.source_status];
  return (
    <div className="source-card">
      <div className="small-heading">Cited source</div>
      {row.referenceHtml ? (
        <Html html={row.referenceHtml} />
      ) : (
        row.reference && <p>{row.reference}</p>
      )}
      {(row.source_locator || row.location) && (
        <p>{row.source_locator || row.location}</p>
      )}
      {links.length > 0 && (
        <ul className="reference-links">
          {links.map((item) => (
            <li key={item.url}>
              <a href={item.url} target="_blank" rel="noopener">
                {item.label} <OutGlyph />
              </a>
            </li>
          ))}
        </ul>
      )}
      {check && (
        <div className="source-audit">
          <strong>{check}</strong>
          {row.source_basis && <p>{row.source_basis}</p>}
        </div>
      )}
      {row.statementHtml && (
        <details className="statement-source">
          <summary>Statement compared</summary>
          <Html html={row.statementHtml} />
        </details>
      )}
    </div>
  );
}
function Record({ row, index }: { row: Evidence; index: Index }) {
  const topics = useTopics();
  const topic = topicFor(topics, "record", row.id);
  const ref = useRef<HTMLElement>(null);
  useLayoutEffect(() => {
    if (ref.current) {
      resolveLinks(ref.current, index);
      return fitWideMath(ref.current);
    }
  }, [row, index]);
  const decl = row.declaration,
    url = row.url || decl?.url,
    lines = row.lines || decl?.lines;
  return (
    <article
      ref={ref}
      className="record"
      data-record={row.id}
      {...topicProps(topics, "record", row.id)}
    >
      <div className="record-line">
        <strong>{kindName[row.kind]}</strong>
        {topic && <span className="record-topic">{topic.name}</span>}
        {(row.verdict || row.relation) && (
          <span className="relation" data-verdict={row.verdict}>
            {human(row.verdict || row.relation)}
          </span>
        )}
      </div>
      {row.html ? <Html html={row.html} /> : <p>{row.note}</p>}
      {row.kind === "ties" && (
        <div className="source-card">
          <div className="small-heading">Formal declaration</div>
          <code>{row.lean_name || decl?.name}</code>
          {decl?.statement && (
            <details
              className="statement-source"
              open={decl.statement.length < 320}
            >
              <summary>Lean statement</summary>
              <pre>{decl.statement}</pre>
            </details>
          )}
          {row.lean_name && (
            <a
              data-open-lean
              className="annotated-source"
              href={leanHref(row.lean_name, decl?.lines?.[0] ?? lines?.[0])}
            >
              Read annotated Lean →
            </a>
          )}
          {url && (
            <a href={url} target="_blank" rel="noopener">
              Lean source{lines?.length ? ` · L${lines.join("–")}` : ""}{" "}
              <OutGlyph />
            </a>
          )}
        </div>
      )}
      {row.kind === "literature_ties" && <LiteratureSource row={row} />}
      {row.questionsHtml?.map((q, i) => (
        <details key={i} className="question">
          <summary dangerouslySetInnerHTML={{ __html: q.question }} />
          <Html html={q.answer} />
        </details>
      ))}
      <details className="source-quote">
        <summary>Exact TeX anchor</summary>
        <code>{row.quote}</code>
      </details>
    </article>
  );
}
type Props = {
  index: Index;
  route: Route;
  page?: Page;
  group?: Anchor;
  preview?: boolean;
  onPin?(): void;
  onClose(): void;
  onExpand(id: string): void;
  onRecord(id: string, anchor: string): void;
};
export function EvidencePane({
  index,
  route,
  page,
  group,
  onClose,
  onExpand,
  onRecord,
  preview,
  onPin,
}: Props) {
  const [copied, setCopied] = useState(false);
  const panel = useRef<HTMLElement>(null);
  useLayoutEffect(() => {
    if (!preview && route.anchor)
      return landSelection(
        route.anchor,
        panel.current?.querySelector<HTMLElement>(".record-line strong") ??
          null,
      );
  }, [preview, route.anchor, route.record]);
  const rows = (group?.records ?? [])
    .map((id) => page?.records[id])
    .filter((r): r is Evidence => !!r);
  const current = route.record
    ? rows.find((r) => r.id === route.record)
    : rows[0];
  const attached = index.expansions.filter((e) =>
    group?.expansions.includes(e.id),
  );
  return (
    <section
      ref={panel}
      className="evidence-panel"
      aria-label="Passage evidence"
    >
      <header className="evidence-heading">
        <h2 className="rail-title">At this passage</h2>
        <button
          className="iconbtn"
          aria-label={preview ? "Keep this passage selected" : "Close evidence"}
          onClick={preview ? onPin : onClose}
        >
          {preview ? "Hold" : "×"}
        </button>
      </header>
      {rows.length > 1 && (
        <div className="record-choices" aria-label="Records at this anchor">
          {rows.map((row, i) => (
            <button
              key={row.id}
              aria-pressed={row.id === current?.id}
              onClick={() => onRecord(row.id, route.anchor ?? "")}
            >
              {kindName[row.kind]}
              {rows.filter((r) => r.kind === row.kind).length > 1
                ? ` ${rows.slice(0, i + 1).filter((r) => r.kind === row.kind).length}`
                : ""}
            </button>
          ))}
        </div>
      )}
      {current && <Record row={current} index={index} />}
      <CertificateLinks record={current?.id} anchor={route.anchor} />
      {page && (
        <ComparisonLinks
          owner={page.id}
          label={route.label}
          quote={current?.quote ?? group?.quote}
        />
      )}
      <PrimerLink
        index={index}
        route={route}
        label={group?.quote.match(/\\label\{([^}]+)\}/)?.[1] || route.label}
      />
      {attached.map((e) => (
        <button className="exp-link" onClick={() => onExpand(e.id)} key={e.id}>
          + {e.title}
        </button>
      ))}
      {current && (
        <QuestionLinks record={current.id} expansion={route.expansion} section={route.section}/>
      )}
      <MapInset
        section={route.section}
        label={group?.quote.match(/\\label\{([^}]+)\}/)?.[1] || route.label}
      />
      <div className="record-links">
        <a className="permalink" href={href(route)}>
          Permalink
        </a>
        {navigator.clipboard && (
          <button
            className="permalink"
            onClick={async () => {
              try {
                await navigator.clipboard.writeText(location.href);
                setCopied(true);
                setTimeout(() => setCopied(false), 1400);
              } catch {}
            }}
          >
            {copied ? "Copied" : "Copy link"}
          </button>
        )}
      </div>
    </section>
  );
}
export function Editions({
  index,
  section,
}: {
  index: Index;
  section: string;
}) {
  const s = index.sections.find((s) => s.id === section);
  const docs = [
    [
      "Short edition",
      pdfPage(index.documents.short, s?.pages),
      "The paper you’re reading",
    ],
    [
      "Expansions",
      index.documents.expansions,
      "The derivations and proofs behind the short text",
    ],
    ["Full edition", index.documents.full, "The expanded editorial account"],
    [
      "Author’s outline",
      index.documents.outline,
      "Michael O. Rubinstein’s original manuscript",
    ],
  ];
  if (index.documents.outlinePrevious)
    docs.push([
      "Earlier deposited outline",
      index.documents.outlinePrevious,
      "The downloadable v1.5.6 edition",
    ]);
  return (
    <ul className="editions">
      {docs.map(([name, url, detail]) => (
        <li key={name}>
          <a href={url} target="_blank" rel="noopener">
            <span>
              <strong>{name}</strong>
              <small>{detail}</small>
            </span>
            <span aria-hidden="true">↗</span>
          </a>
        </li>
      ))}
    </ul>
  );
}
export function SourceLinks() {
  return (
    <div className="source-links">
      <a href={statusUrl} target="_blank" rel="noopener">
        Mathematical status <OutGlyph />
      </a>
      <a href={repo} target="_blank" rel="noopener">
        Source and data <OutGlyph />
      </a>
      <a
        href={repo + "/blob/main/THIRD_PARTY.md"}
        target="_blank"
        rel="noopener"
      >
        Credits <OutGlyph />
      </a>
    </div>
  );
}
