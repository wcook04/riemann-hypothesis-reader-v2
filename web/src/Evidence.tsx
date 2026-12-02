import { lazy, Suspense, useState } from "react";
import type { Anchor, Evidence, Index, Page } from "./api";
import { repo, statusUrl } from "./api";
import { href, pdfPage, type Route } from "./navigation";
import { OutGlyph } from "./glyphs";
import ProofOverview from "./map/ProofOverview";
import type { DockTab } from "./dock/PassageDock";
const PassageDock = lazy(() =>
  import("./dock/PassageDock").then((module) => ({
    default: module.PassageDock,
  })),
);
export { kindName } from "./dock/Passage";

type Props = {
  tab?: DockTab;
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
  tab = "context",
}: Props) {
  const [copied, setCopied] = useState(false);
  const rows = (group?.records ?? [])
    .map((id) => page?.records[id])
    .filter((r): r is Evidence => !!r);
  const current = rows.find((r) => r.id === route.record) ?? rows[0];
  return (
    <section
      className="evidence-panel passage-pane"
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
      {page && group && (
        <Suspense
          fallback={
            tab === "context" || tab === "map" ? (
              <ProofOverview
                index={index}
                section={route.section}
                label={route.label}
                compact
              />
            ) : (
              <p role="status">Opening this passage…</p>
            )
          }
        >
          <PassageDock
            key={page.id + "/" + route.anchor}
            {...{
              index,
              route,
              page,
              group,
              rows,
              current,
              tab,
              preview,
              onExpand,
              onRecord,
            }}
          />
        </Suspense>
      )}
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
              } catch {
                /* Browser may deny clipboard access. */
              }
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
