import { useState, type ReactNode } from "react";
import type { Evidence } from "../api";
import { OutGlyph } from "../glyphs";
import { basisLabel, type Basis } from "./context";

export const kindName = {
  notes: "Margin note",
  ties: "Lean comparison",
  literature_ties: "Literature comparison",
};
export const human = (word?: string) => word?.replaceAll("_", " ");
export function Html({ html }: { html?: string }) {
  return html ? (
    <div className="evidence-copy" dangerouslySetInnerHTML={{ __html: html }} />
  ) : null;
}

/** PassageAnnotation in the RH / Navier–Stokes reader, using the reviewed HTML for these exact words. */
export function PassageAnnotation({
  row,
  topic,
  basis,
}: {
  row: Evidence;
  topic?: string;
  basis?: Basis;
}) {
  const copy = row.html ? <Html html={row.html} /> : <p>{row.note}</p>;
  return (
    <section
      className="phrase-card passage-annotation"
      aria-label="Passage annotation"
      data-dock-layer="annotation"
    >
      {/* The Navier–Stokes and Euler readers' held bar: a topic swatch and its
          name. A margin note needs no kind label; comparisons keep theirs. */}
      <div className="record-line">
        {topic && <span className="record-swatch" aria-hidden="true" />}
        <strong>{topic ?? kindName[row.kind]}</strong>
        {topic && row.kind !== "notes" && (
          <span className="record-kind">{kindName[row.kind]}</span>
        )}
        {(row.verdict || row.relation) && (
          <span className="relation" data-verdict={row.verdict}>
            {human(row.verdict || row.relation)}
          </span>
        )}
      </div>
      {basis && basis !== "exact" && (
        <small className="dock-scope">{basisLabel[basis]}</small>
      )}
      <div className="passage-annotation__text context__lead">{copy}</div>
    </section>
  );
}

/** RecordDock.AlsoHere: selecting another item keeps the same marked words in the paper. */
export function AlsoHere({
  rows,
  active,
  onPick,
}: {
  rows: Evidence[];
  active?: string;
  onPick(id: string): void;
}) {
  if (rows.length < 2) return null;
  return (
    <div
      className="lean-page__also record-choices"
      aria-label="Records at this anchor"
    >
      <span>At these words</span>
      {rows.map((row, i) => (
        <button
          key={row.id}
          type="button"
          aria-pressed={row.id === active}
          onClick={() => onPick(row.id)}
        >
          {kindName[row.kind]}
          {rows.filter((item) => item.kind === row.kind).length > 1
            ? " " +
              rows.slice(0, i + 1).filter((item) => item.kind === row.kind)
                .length
            : ""}
        </button>
      ))}
    </div>
  );
}

/** Frontier Pane.Fold's marker and question/answer layout, using native disclosures so individual questions remain addressable. */
export function QuestionRows({ rows }: { rows: Evidence[] }) {
  const pairs = rows.flatMap((row) => row.questionsHtml ?? []);
  if (!pairs.length) return null;
  return (
    <section className="asks" aria-label="Questions on this annotation">
      {pairs.map((item, i) => (
        <details key={i} className="ask question">
          <summary className="ask__q">
            <span className="ask__mark" aria-hidden="true" />
            <span
              className="ask__text"
              dangerouslySetInnerHTML={{ __html: item.question }}
            />
          </summary>
          <div className="ask__a">
            <Html html={item.answer} />
          </div>
        </details>
      ))}
    </section>
  );
}

/** The essay reader’s NoteRow puts the source and locator together and the longer verification behind it. */
export function LiteratureSource({
  row,
  full = false,
  basis,
}: {
  row: Evidence;
  full?: boolean;
  basis?: Basis;
}) {
  const [checked, setChecked] = useState(false);
  const links = [...(row.sources ?? [])];
  if (row.source_url && !links.some((item) => item.url === row.source_url))
    links.unshift({ label: "Primary source", url: row.source_url });
  const check =
    row.source_status &&
    {
      confirmed: "Locator confirmed",
      partial: "Partly verified",
      pending: "Locator awaiting confirmation",
    }[row.source_status];
  return (
    <article className="snote source-card" data-source-id={row.id}>
      <div className="small-heading">
        Cited source{basis && basis !== "exact" && " · " + basisLabel[basis]}
      </div>
      <div className="snote__heading">
        {row.referenceHtml ? (
          <Html html={row.referenceHtml} />
        ) : (
          row.reference && <p>{row.reference}</p>
        )}
      </div>
      {(row.source_locator || row.location) && (
        <p className="snote__whose">{row.source_locator || row.location}</p>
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
      {full && <Html html={row.html} />}
      {check && (
        <div className="source-audit">
          <button
            className="snote__head"
            aria-expanded={checked}
            onClick={() => setChecked(!checked)}
          >
            <strong>{check}</strong>
            {row.source_basis && (
              <span aria-hidden="true"> {checked ? "−" : "+"}</span>
            )}
          </button>
          {checked && row.source_basis && (
            <div className="snote__body">
              <p>{row.source_basis}</p>
            </div>
          )}
        </div>
      )}
      {row.statementHtml && (
        <details className="statement-source">
          <summary>Statement compared</summary>
          <Html html={row.statementHtml} />
        </details>
      )}
    </article>
  );
}

export function DockSection({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <section className="dock-section">
      <h3 className="small-heading">{title}</h3>
      {children}
    </section>
  );
}
