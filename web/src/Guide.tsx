import { useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { useFile, type Index } from "./api";
import { Rich, type Links } from "./archive/Rich";
import type { Catalog, Outline } from "./archive/model";
import { leanHref } from "./lean/route";
import { href, type Route } from "./navigation";
import {
  contextualPrimers,
  guideHref,
  guidesFile,
  inSection,
  passageLink,
  type GuideData,
  type RouteData,
} from "./guide/model";
import "./guide/guide.css";

function Fold({ title, children }: { title: string; children: ReactNode }) {
  return (
    <details className="guide-fold">
      <summary>{title}</summary>
      {children}
    </details>
  );
}
function Passages({
  ids,
  index,
  outline,
}: {
  ids: string[];
  index: Index;
  outline: Outline;
}) {
  return (
    <ul className="guide-links">
      {ids.map((id) => {
        const target = passageLink(index, outline, id);
        return (
          <li key={id}>
            <a href={target.href}>{target.title}</a>
            <small>{target.label}</small>
          </li>
        );
      })}
    </ul>
  );
}

export function Guide({ index, route }: { index: Index; route: Route }) {
  const data = useFile<GuideData>(guidesFile);
  const routeData = useFile<RouteData>("./data/guide.json");
  const outline = useFile<Outline>("./data/record/outline.json");
  const declarations = useFile<Catalog>("./data/declarations.json");
  const [query, setQuery] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);
  const ready = !!(
    data?.value &&
    routeData?.value &&
    outline?.value &&
    declarations?.value
  );
  useLayoutEffect(() => {
    if (ready && route.term) heading.current?.focus();
  }, [route.term, route.panel, ready]);
  if (
    !data?.value ||
    !routeData?.value ||
    !outline?.value ||
    !declarations?.value
  )
    return (
      <p role="status">
        {data?.error ||
          routeData?.error ||
          outline?.error ||
          declarations?.error ||
          "Opening the reading guide…"}
      </p>
    );
  const guides = data.value,
    stops = routeData.value.route;
  const links: Links = {
    outline: outline.value,
    declarations: declarations.value,
  };
  const math = (text: string) => <Rich text={text} links={links} />;
  const passages = (ids: string[]) => (
    <Passages ids={ids} index={index} outline={links.outline} />
  );
  const glossary = route.panel === "glossary";
  const detail = route.term;
  const term =
    glossary && detail
      ? guides.glossary.find((g) => g.term === detail)
      : undefined;
  const primer =
    !glossary && detail?.startsWith("primer:")
      ? guides.primer.find((p) => p.id === detail.slice(7))
      : undefined;
  const showcase =
    !glossary && detail?.startsWith("showcase:")
      ? guides.showcase.find((p) => p.anchor_id === detail.slice(9))
      : undefined;
  const section = index.sections.find((s) => s.id === route.section);
  const aid = guides.section_aids.find((s) => s.section === route.section);
  const primers = contextualPrimers(
    guides.primer,
    index,
    links.outline,
    route.section,
    route.label,
  );
  const termsHere = guides.glossary.filter((t) =>
    inSection(index, links.outline, route.section, [
      t.introduced_at,
      ...t.used_at,
    ]),
  );
  const featuredHere = guides.showcase.filter((s) =>
    inSection(index, links.outline, route.section, [s.anchor_id]),
  );
  const guide = (term?: string) => guideHref(route, "guide", term);
  const glossaryUrl = (name?: string) => guideHref(route, "glossary", name);
  const resultList = (rows: { label: string; url: string }[]) => (
    <ul className="guide-links">
      {rows.map((row) => (
        <li key={row.url}>
          <a href={row.url}>{row.label}</a>
        </li>
      ))}
    </ul>
  );
  const primerList = (rows: typeof primers) =>
    resultList(
      rows.map((p) => ({ label: p.title, url: guide("primer:" + p.id) })),
    );
  const showcaseList = (rows: typeof guides.showcase) =>
    resultList(
      rows.map((s) => ({
        label: passageLink(index, links.outline, s.anchor_id).title,
        url: guide("showcase:" + s.anchor_id),
      })),
    );
  const termList = (rows: typeof termsHere) =>
    resultList(rows.map((t) => ({ label: t.term, url: glossaryUrl(t.term) })));
  const filter = query.trim().toLowerCase();
  const matches = guides.glossary
    .filter(
      (t) =>
        !filter ||
        [t.term, t.tex, t.definition].join(" ").toLowerCase().includes(filter),
    )
    .sort((a, b) => a.term.localeCompare(b.term));
  return (
    <section className="reader-guide">
      <nav className="guide-tabs" aria-label="Reading guide views">
        <a aria-current={!glossary ? "page" : undefined} href={guide()}>
          Guide
        </a>
        <a aria-current={glossary ? "page" : undefined} href={glossaryUrl()}>
          Glossary
        </a>
        <a href="#archive">Full record ↗</a>
      </nav>
      {detail ? (
        <>
          <a className="guide-back" href={glossary ? glossaryUrl() : guide()}>
            ← {glossary ? "All terms" : "Reading guide"}
          </a>
          <h3 ref={heading} tabIndex={-1}>
            {term?.term ||
              primer?.title ||
              (showcase &&
                passageLink(index, links.outline, showcase.anchor_id).title) ||
              "Entry unavailable"}
          </h3>
          {term ? (
            <>
              {term.tex && (
                <p>{math("$" + term.tex.replace(/^\$|\$$/g, "") + "$")}</p>
              )}
              <p>{math(term.definition)}</p>
              {term.convention && <p>{math(term.convention)}</p>}
              {term.differs_from_paper && (
                <>
                  <h4>Formal convention</h4>
                  <p>{math(term.differs_from_paper)}</p>
                </>
              )}
              <h4>Introduced in</h4>
              {passages([term.introduced_at])}
              {!!term.used_at.length && (
                <>
                  <h4>Used in</h4>
                  {passages(term.used_at)}
                </>
              )}
              {!!term.lean.length && (
                <>
                  <h4>Related Lean declarations</h4>
                  <ul className="guide-links">
                    {term.lean.map((name) => {
                      // The pinned catalogue gives the coarse level bound its unqualified declaration key.
                      const key =
                        name === "New.Data.log_N_mem_Icc"
                          ? "log_N_mem_Icc"
                          : name;
                      const declaration = links.declarations[key];
                      return (
                        <li key={name}>
                          {declaration ? (
                            <a
                              href={leanHref(
                                key,
                                Number(declaration.url.match(/#L(\d+)/)?.[1]) ||
                                  undefined,
                              )}
                            >
                              {declaration.title}
                            </a>
                          ) : (
                            <code>{name}</code>
                          )}
                        </li>
                      );
                    })}
                  </ul>
                </>
              )}
            </>
          ) : primer ? (
            <>
              <p className="guide-panel__who">
                For {primer.for.replace(/^for /i, "")}.
              </p>
              <div className="guide-panel__text">
                <p>{math(primer.text)}</p>
              </div>
              <h4>Where this is used</h4>
              {passages(primer.needed_at)}
            </>
          ) : showcase ? (
            <>
              <p>{math(showcase.why)}</p>
              {passages([showcase.anchor_id])}
            </>
          ) : (
            <p>This guide has no entry with that name.</p>
          )}
        </>
      ) : glossary ? (
        <>
          <label className="search-label">
            Find a term
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Name, symbol or definition"
            />
          </label>
          {!filter && termsHere.length > 0 && (
            <Fold title={"In this section (" + termsHere.length + ")"}>
              {termList(termsHere)}
            </Fold>
          )}
          <h3>
            {filter
              ? matches.length + " matching terms"
              : "All " + matches.length + " terms"}
          </h3>
          {termList(matches)}
          {!matches.length && <p role="status">No matching terms.</p>}
        </>
      ) : (
        <>
          {aid && section ? (
            <>
              <h3>{section.title}</h3>
              <p className="guide-panel__lead">{math(aid.aid)}</p>
            </>
          ) : (
            <>
              <h3>Where to begin</h3>
              <p className="guide-panel__lead">
                The introduction sets out how a bound on a prime sum enters the
                argument. The reading guide follows the same estimate through
                the proof.
              </p>
              <a
                href={guideHref(
                  {
                    ...route,
                    section: "sec-list",
                    anchor: undefined,
                    record: undefined,
                    label: undefined,
                    expansion: undefined,
                    owner: undefined,
                  },
                  "guide",
                )}
              >
                Read the introduction guide →
              </a>
            </>
          )}
          {primers.length > 0 && (
            <>
              <h4>Primers for this section</h4>
              {primerList(primers.slice(0, 3))}
              {primers.length > 3 && (
                <Fold
                  title={
                    "More primers for this section (" +
                    (primers.length - 3) +
                    ")"
                  }
                >
                  {primerList(primers.slice(3))}
                </Fold>
              )}
            </>
          )}
          {featuredHere.length > 0 && (
            <>
              <h4>Featured in this section</h4>
              {showcaseList(featuredHere)}
            </>
          )}
          {termsHere.length > 0 && (
            <Fold title={"Terms in this section (" + termsHere.length + ")"}>
              {termList(termsHere)}
            </Fold>
          )}
          <Fold title={"The argument in " + stops.length + " steps"}>
            <ol className="guide-list">
              {stops.map((s) => (
                <li key={s.n}>
                  <details>
                    <summary>
                      <span className="route-no">{s.n}</span>
                      {math(s.title)}
                    </summary>
                    <p>{math(s.statement)}</p>
                    <p>{math(s.explanation)}</p>
                    {passages([s.anchor_id])}
                  </details>
                </li>
              ))}
            </ol>
          </Fold>
          <Fold title={"Section guides (" + guides.section_aids.length + ")"}>
            {resultList(
              guides.section_aids.map((s) => ({
                label:
                  index.sections.find((x) => x.id === s.section)?.title ||
                  s.section,
                url: guideHref({ section: s.section }, "guide"),
              })),
            )}
          </Fold>
          <Fold title={"All primers (" + guides.primer.length + ")"}>
            {primerList(guides.primer)}
          </Fold>
          <Fold title={"Featured passages (" + guides.showcase.length + ")"}>
            {showcaseList(guides.showcase)}
          </Fold>
          {aid && (
            <a
              className="guide-read"
              href={href({ ...route, panel: undefined, term: undefined })}
            >
              Read this section →
            </a>
          )}
        </>
      )}
    </section>
  );
}
