import {
  lazy,
  Suspense,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  type MouseEvent,
  type ReactNode,
} from "react";
import {
  useFile,
  repo,
  statusUrl,
  type Index,
  type Page,
  type Section,
  type Expansion,
} from "./api";
import {
  front,
  href,
  locate,
  pdfPage,
  readRoute,
  type Route,
} from "./navigation";
import { Contents } from "./Contents";
import { EvidencePane, Editions, SourceLinks, kindName } from "./Evidence";
import {
  Paper,
  Insertion,
  labelMarker,
  marker,
  markerInView,
  revealMarker,
} from "./Paper";
import { Modal } from "./Modal";
import { OutGlyph } from "./glyphs";
import { tour, useTour } from "./tour/tourState";
import { leanHref } from "./lean/route";
import { CertificateLinks } from "./certificates/CertificateLinks";
import { ComparisonLinks } from "./comparisons/ComparisonLinks";
import PrimerLink from "./guide/PrimerLink";
import { QuestionLinks } from "./questions/QuestionLinks";
import { captureSelection } from "./family/selectionFlight";
import { PassageSteps } from "./family/PassageSteps";
import { Header } from "./Header";
import { ModeSwitch } from "./family/ModeSwitch";
import { PaperSplit } from "./family/PaperSplit";
import { useFollow } from "./family/useFollow";
import { MarginDetail } from "./family/MarginDetail";
import { PaneTabs, paneTabs, selectedPane, type Pane } from "./family/PaneTabs";
import {
  useReadingHistory,
  savedReadingPlace,
  useManuscript,
  visibleSection,
  visitSection,
  captureReadingPlace,
  restoreReadingPlace,
  retainingManuscriptPlace,
} from "./family/manuscript";
import { MapInset } from "./MapInset";

const Tour = lazy(() => import("./tour/Tour"));
const Questions = lazy(() => import("./questions/Questions"));
const LeanSourceLayer = lazy(() => import("./lean/LeanSource"));
const MapView = lazy(() => import("./map/MapView"));
const Search = lazy(() => import("./search/Search"));
const ArchiveView = lazy(() => import("./archive/ArchiveView"));
const Guide = lazy(() => import("./Guide").then((m) => ({ default: m.Guide })));
const navigate = (r: Route) => {
  if (location.hash === href(r)) return;
  if (tour.running()) tour.navigate(href(r));
  else location.hash = href(r);
};
const scrollToTarget = (el: HTMLElement | null | undefined) => {
  if (el) {
    el.scrollIntoView({ block: "center" });
    el.focus({ preventScroll: true });
  }
};
function readingBounds(host: HTMLElement) {
  const box = host.getBoundingClientRect();
  const header = host.querySelector(host.id === "paper" ? ".paper-tools" : ".exp-head");
  return {
    top: Math.max(box.top, header?.getBoundingClientRect().bottom ?? box.top),
    bottom: box.bottom,
  };
}
// The narrowest reading margin that still sets an expansion at a readable
// measure (about 46 characters of the reader's serif with its padding).
// The paper keeps its own reading measure beside it.
const sideMinimum = { margin: 440, paper: 600 };
// With more room, an opened expansion takes its own full-height column between
// the paper and the companion. The reader's width, less the contents rail,
// decides; neither depends on which layout is showing, so it cannot flip.
const columnMinimum = { paper: 640, expansion: 480, companion: 420 };
const columnsRoom =
  columnMinimum.paper + columnMinimum.expansion + columnMinimum.companion;
const popoverClosed = (r: Route): Route => ({
  ...r,
  panel: undefined,
  term: undefined,
});
function useMedia(query: string) {
  const [matches, setMatches] = useState(() => window.matchMedia(query).matches);
  useEffect(() => {
    const m = window.matchMedia(query),
      update = () => setMatches(m.matches);
    m.addEventListener("change", update);
    return () => m.removeEventListener("change", update);
  }, [query]);
  return matches;
}
// Auto select | Manual stays labelled at every width, as in Frontier's pane band
// (read/Pane.tsx); the paper toolbar carries it because the companion follows the paper.
function DockMode({
  manual,
  auto,
  hold,
}: {
  manual: boolean;
  auto(): void;
  hold(): void;
}) {
  return (
    <ModeSwitch
      className="paper-mode"
      manual={manual}
      onManual={hold}
      onAuto={auto}
    />
  );
}
function Summary({
  index,
  section,
  exps,
  onExpand,
  route,
  page,
  pane,
  showContents,
}: {
  index: Index;
  section: Section;
  exps: Expansion[];
  page?: Page;
  pane: Pane;
  showContents: boolean;
  onExpand(id: string): void;
  route: Route;
}) {
  const contents = showContents && (
    <details className="summary-contents" open>
      <summary>Contents and topics</summary>
      <Contents index={index} route={route} />
    </details>
  );
  if (pane === "map")
    return (
      <section className="summary">
        <MapInset
          index={index}
          owner={route.owner || route.expansion || route.section}
          anchor={route.anchor}
          record={route.record}
          section={route.section}
          label={route.label}
        />
        {contents}
      </section>
    );
  if (pane === "sources" || pane === "compare") {
    const ties = Object.values(page?.records ?? {}).filter(
      (row) => row.kind === "ties" || row.kind === "literature_ties",
    );
    return (
      <section className="summary section-evidence">
        <h2>
          {pane === "sources" ? "Sources" : "Comparisons"} in this section
        </h2>
        {ties.length === 0 ? (
          <p>This section has no marked comparisons.</p>
        ) : (
          <ul>
            {ties.map((row) => (
              <li key={row.id}>
                <a href={href({ section: section.id, record: row.id, pane })}>
                  {row.lean_name || row.ref || row.reference || row.id}
                </a>
                <small>{kindName[row.kind]}</small>
              </li>
            ))}
          </ul>
        )}
        {pane === "sources" ? (
          <Editions index={index} section={section.id} />
        ) : (
          <a href="#archive/comparisons">Comparisons across editions →</a>
        )}
      </section>
    );
  }
  return (
    <section className="summary">
      <MapInset
        index={index}
        owner={route.owner || route.expansion || route.section}
        anchor={route.anchor}
        record={route.record}
        section={route.section}
        label={route.label}
      />
      {contents}
      {!exps.length && (
        <p className="margin-hint">
          Use the <a href={href({ ...route, panel: "guide" })}>reading guide</a>{" "}
          to follow the argument across sections.
        </p>
      )}
      {section.pages && (
        <span className="sr-only">Print location: {section.pages}</span>
      )}
      <QuestionLinks section={section.id} />
      <details className="dock-provenance">
        <summary>Extra details</summary>
        {exps.length > 0 && (
          <>
            <h3 className="small-heading">Expansions in this section</h3>
            <ul className="exp-list">
              {exps.slice(0, 4).map((e) => (
                <li key={e.id}>
                  <button onClick={() => onExpand(e.id)}>
                    <span aria-hidden="true">+</span>
                    {e.title}
                  </button>
                </li>
              ))}
            </ul>
          </>
        )}
        <a className="all-passages" href={href({ ...route, panel: "passages" })}>
          All notes and expansions →
        </a>
        <PrimerLink index={index} route={route} label={route.label} />
        <SourceLinks />
      </details>
    </section>
  );
}
function PassageIndex({ index, page }: { index: Index; page: Page }) {
  const [filter, setFilter] = useState("");
  const items = useMemo(() => {
    const result: { id: string; name: string; label: string; to: Route }[] = [];
    for (const [anchor, group] of Object.entries(page.anchors)) {
      for (const id of group.expansions) {
        const exp = index.expansions.find((e) => e.id === id);
        if (exp)
          result.push({
            id,
            name: "Expansion",
            label: exp.title,
            to: { section: page.id, expansion: id },
          });
      }
      for (const id of group.records) {
        const row = page.records[id];
        const template = document.createElement("template");
        template.innerHTML = row.html || "";
        template.content
          .querySelectorAll("annotation")
          .forEach((el) => el.remove());
        const text = (template.content.textContent || row.note)
          .replace(/\s+/g, " ")
          .trim();
        result.push({
          id,
          name: kindName[row.kind],
          label: text.length > 130 ? text.slice(0, 127) + "…" : text,
          to: { section: page.id, owner: page.id, record: id, anchor },
        });
      }
    }
    return result;
  }, [page, index]);
  const shown = items.filter((i) =>
    (i.name + " " + i.label + " " + i.id)
      .toLowerCase()
      .includes(filter.toLowerCase()),
  );
  return (
    <>
      <label className="search-label">
        Find a passage
        <input
          placeholder="Filter by words or type of record"
          type="search"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
        />
      </label>
      <ul className="passage-index">
        {shown.map((i) => (
          <li key={i.id}>
            <a href={href(i.to)}>
              <small>{i.name}</small>
              {i.label}
            </a>
          </li>
        ))}
      </ul>
      {!shown.length && <p>No records match.</p>}
    </>
  );
}
function ExpansionBody({
  exp,
  page,
  error,
  index,
  onClose,
  onSource,
  children,
}: {
  exp: Expansion;
  page?: Page;
  error?: string;
  index: Index;
  onClose(): void;
  /** Beside the paper: return the reader to the + Detail it came from. */
  onSource?(): void;
  children?: ReactNode;
}) {
  return (
    <section
      id={"expansion-" + exp.id}
      data-expansion={exp.id}
      className="expansion"
      tabIndex={-1}
      aria-label={exp.title}
    >
      <div className="exp-head">
        <span className="small-heading">Expansion · {exp.kind}</span>
        {onSource && (
          <button
            type="button"
            className="exp-source"
            onClick={onSource}
            title="Show where this expansion belongs in the paper"
          >
            <span aria-hidden="true">←</span> Source in paper
          </button>
        )}
        <button
          onClick={onClose}
          aria-label="Close expansion"
          className="iconbtn"
        >
          ×
        </button>
      </div>
      <h3>{exp.title}</h3>
      <CertificateLinks expansion={exp.id} />
      {page ? (
        <Paper page={page} index={index} />
      ) : (
        <p role="status">{error ?? "Opening the expansion…"}</p>
      )}
      {children}
      {exp.source && (
        <details className="source-quote">
          <summary>Source passage in the full edition</summary>
          <code>{exp.source.quote}</code>
          <a
            href={
              repo +
              "/blob/main/paper/Rubinstein-full-edition.tex#L" +
              exp.source.tex_lines.join("-L")
            }
            target="_blank"
            rel="noopener"
          >
            Full-edition TeX · lines {exp.source.tex_lines.join("–")} ↗
          </a>
        </details>
      )}
      <footer>
        <a
          href={pdfPage(index.documents.expansions, exp.page)}
          target="_blank"
          rel="noopener"
        >
          Supplement PDF <OutGlyph />
        </a>
        {(exp.fullEditionPage || exp.fullSectionPage) && (
          <a
            href={pdfPage(
              index.documents.full,
              exp.fullEditionPage || exp.fullSectionPage,
            )}
            target="_blank"
            rel="noopener"
          >
            {exp.fullEditionPage
              ? "Full-edition passage · p. " + exp.fullEditionPage
              : "Full edition · section begins p. " + exp.fullSectionPage}{" "}
            <OutGlyph />
          </a>
        )}
        <button onClick={onClose}>
          {onSource ? "Close · back to passage" : "Back to passage ↑"}
        </button>
      </footer>
    </section>
  );
}
function Reader({
  index,
  route,
  onReadingSection,
  active,
}: {
  index: Index;
  route: Route;
  onReadingSection(id: string): void;
  active: boolean;
}) {
  const manuscript = useManuscript(
    index,
    route.section,
    active && route.format !== "pdf",
  );
  const currentPaper = manuscript.pages[route.section];
  useReadingHistory(!!currentPaper);
  const paperRef = useRef<HTMLElement>(null);
  const settlingSection = useRef(false);
  const scrolledSection = useRef<string | undefined>(undefined);
  const entry = index.sections.find((s) => s.id === route.section);
  const isFront = route.section === "front";
  const section = isFront ? index.sections[1] : entry;
  const page = section && manuscript?.pages[section.id];
  const atSourceRef = useRef(true);
  const abstract = manuscript?.pages.front;
  const pane = selectedPane(route.pane);
  // The address names the visible paper section and, separately, an opened
  // expansion. Beside the paper the expansion stays open while the reader
  // moves through other sections; its source passage remains in its own.
  const exp = index.expansions.find((e) => e.id === route.expansion);
  const pdfLabel = route.label ? index.labels[route.label] : undefined;
  const pdfExpansionId =
    pdfLabel?.kind === "section"
      ? undefined
      : pdfLabel?.id ?? route.owner ?? (exp?.section === route.section ? exp?.id : undefined);
  const pdfExpansion = index.expansions.find((item) => item.id === pdfExpansionId);
  const pdfDocument = pdfExpansion
    ? index.documents.expansions
    : index.documents.short;
  const pdfAddress = pdfPage(
    pdfDocument,
    pdfLabel?.pdfPage ?? pdfLabel?.page ?? pdfExpansion?.page ?? entry?.pages,
  );
  const pdfTitle = pdfExpansion ? "supplement PDF" : "short-edition PDF";
  const srcPage = exp && manuscript?.pages[exp.section];
  const atSource = !!exp && exp.section === section?.id;
  atSourceRef.current = !exp || atSource;
  const expFile = useFile<Page>(exp?.file);
  const expPage = expFile?.value;
  const nested = !!exp && route.owner === exp.id;
  const owner = nested ? expPage : page;
  const anchorId =
    route.anchor ||
    (route.record &&
      Object.keys(owner?.anchors ?? {}).find((k) =>
        owner!.anchors[k].records.includes(route.record!),
      ));
  const group = anchorId ? owner?.anchors[anchorId] : undefined;
  const expAnchor =
    exp &&
    srcPage &&
    Object.keys(srcPage.anchors).find((k) =>
      srcPage.anchors[k].expansions.includes(exp.id),
    );
  const small = useMedia("(max-width: 839px)");
  const wide = useMedia("(min-width: 1200px)");
  // An expansion opens beside the paper when the reading margin can hold a
  // column of reading measure; otherwise it stays inline at its passage.
  const railRef = useRef<HTMLElement>(null);
  const sidePanel = useRef<HTMLDivElement>(null);
  const [roomBeside, setRoomBeside] = useState(false);
  useLayoutEffect(() => {
    if (!active) return;
    const rail = railRef.current;
    const paper = paperRef.current;
    if (small || !rail || !paper) return setRoomBeside(false);
    const measure = () =>
      setRoomBeside(
        rail.getBoundingClientRect().width >= sideMinimum.margin &&
          paper.getBoundingClientRect().width >= sideMinimum.paper,
      );
    const resize = new ResizeObserver(measure);
    resize.observe(rail);
    resize.observe(paper);
    measure();
    return () => resize.disconnect();
  }, [active, small]);
  const [contentsOpen, setContentsOpen] = useState(true);
  const contentsRail = wide && contentsOpen;
  const readerRef = useRef<HTMLElement>(null);
  const [roomForColumns, setRoomForColumns] = useState(false);
  useLayoutEffect(() => {
    // Keep the columns while Maps hides the reader. A zero-width measurement
    // would rewrap the paper on return and fight its saved scroll position.
    if (!active) return;
    const reader = readerRef.current;
    if (small || !reader) return setRoomForColumns(false);
    const contents = reader.querySelector<HTMLElement>(".reader-contents-rail");
    const measure = () =>
      setRoomForColumns(
        reader.clientWidth -
          (contentsRail && contents ? contents.offsetWidth : 0) >=
          columnsRoom,
      );
    const resize = new ResizeObserver(measure);
    resize.observe(reader);
    if (contents) resize.observe(contents);
    measure();
    return () => resize.disconnect();
  }, [active, small, contentsRail]);
  const side = !small && (roomBeside || roomForColumns);
  const sideRef = useRef(side);
  sideRef.current = side;
  const sideExpansion = side && !!exp && !!expAnchor && route.format !== "pdf";
  const columns = sideExpansion && roomForColumns;
  const priorPlacement = useRef({ beside: sideExpansion, id: exp?.id });
  let movedPassage: { offset?: number; focused: boolean } | undefined;
  const expansionTarget = () => {
    if (!exp) return null;
    if (route.label) return labelMarker(exp.id, route.label);
    return nested && anchorId ? marker(exp.id, anchorId) : null;
  };
  // The inline and side expansion mount in different scrollports. Carry a
  // visible destination across the move, including its keyboard focus.
  if (active && priorPlacement.current.beside !== sideExpansion) {
    const oldHost = priorPlacement.current.beside ? sidePanel.current : paperRef.current;
    const mark = expansionTarget();
    if (priorPlacement.current.id === exp?.id && oldHost && mark && oldHost.contains(mark)) {
      const view = readingBounds(oldHost);
      const top = mark.getBoundingClientRect().top;
      const visible = top >= view.top && top < view.bottom;
      const focused = document.activeElement === mark;
      if (visible || focused) {
        // The viewport can already have rewrapped the old column by this point.
        movedPassage = { offset: visible ? top - view.top : undefined, focused };
      }
    }
  }
  // Changing the columns rewraps the paper. Hold the expansion's source line
  // unless a visible destination is moving into the paper itself.
  const columnSource = useRef<{ mark: HTMLElement; top: number } | null>(null);
  const shownColumns = useRef(columns);
  const lastSource = useRef(expAnchor);
  if (shownColumns.current !== columns) {
    shownColumns.current = columns;
    const source = srcPage && (expAnchor ?? lastSource.current);
    const mark = source ? marker(srcPage.id, source) : null;
    columnSource.current =
      mark && markerInView(mark)
        ? { mark, top: mark.getBoundingClientRect().top }
        : null;
  }
  if (expAnchor) lastSource.current = expAnchor;
  useLayoutEffect(() => {
    priorPlacement.current = { beside: sideExpansion, id: exp?.id };
    const held = columnSource.current;
    const moved = movedPassage;
    const paper = paperRef.current;
    const host = sideExpansion ? sidePanel.current : paper;
    const address = location.hash;
    columnSource.current = null;
    if (!paper || (!held && !moved)) return;
    const started = performance.now();
    const events = ["wheel", "touchmove", "pointerdown", "keydown"];
    const watched = host && host !== paper ? [paper, host] : [paper];
    let frame = 0;
    const finish = () => {
      cancelAnimationFrame(frame);
      for (const element of watched)
        for (const name of events) element.removeEventListener(name, finish);
    };
    const retain = () => {
      if (location.hash !== address) return finish();
      if (held?.mark.isConnected && (!moved || host !== paper)) {
        const shift = held.mark.getBoundingClientRect().top - held.top;
        if (Math.abs(shift) > 1) paper.scrollTop += shift;
      }
      if (moved && host) {
        const target = expansionTarget();
        if (target && host.contains(target)) {
          const view = readingBounds(host);
          const offset = moved.offset ?? (view.bottom - view.top) / 2;
          const top = Math.min(view.top + offset, view.bottom - 24);
          const shift = target.getBoundingClientRect().top - top;
          if (Math.abs(shift) > 1) host.scrollTop += shift;
          if (moved.focused && document.activeElement === document.body) {
            if (route.label) target.tabIndex = -1;
            target.focus({ preventScroll: true });
          }
        }
      }
      if (performance.now() - started < 450)
        frame = requestAnimationFrame(retain);
      else finish();
    };
    for (const element of watched)
      for (const name of events)
        element.addEventListener(name, finish, { passive: true });
    retain();
    return finish;
  }, [columns, sideExpansion, exp?.id]);
  const [holdOverview, setHoldOverview] = useState(false);
  const [followingExpansion, setFollowingExpansion] = useState<string>();
  useEffect(() => {
    setFollowingExpansion(undefined);
    const paper = paperRef.current;
    if (!paper || !sideExpansion || !exp) return;
    const follow = () => setFollowingExpansion(exp.id);
    // Opening changes the column widths and may scroll the source into view.
    // Only reader input starts passage following in that first section.
    const events = ["wheel", "touchmove", "pointerdown", "keydown"];
    for (const name of events)
      paper.addEventListener(name, follow, { passive: true, once: true });
    return () => {
      for (const name of events) paper.removeEventListener(name, follow);
    };
  }, [sideExpansion, exp?.id]);
  const autoPick = useFollow(
    page,
    expPage,
    active && !anchorId && !holdOverview && route.format !== "pdf",
    !sideExpansion || !atSource || followingExpansion === exp?.id,
  );
  const autoPage =
    autoPick?.owner === expPage?.id
      ? expPage
      : autoPick && manuscript?.pages[autoPick.owner];
  const autoGroup = autoPick && autoPage?.anchors[autoPick.anchor];
  const autoRoute: Route | undefined =
    autoPick && autoGroup && section
      ? {
          section: autoPick.owner === expPage?.id ? section.id : autoPick.owner,
          expansion:
            autoPick.owner === expPage?.id || sideExpansion
              ? exp?.id
              : undefined,
          owner: autoPick.owner,
          anchor: autoPick.anchor,
          record: autoGroup.records[0],
        }
      : undefined;
  const [quiet, setQuiet] = useState(() => {
    try {
      return localStorage.getItem("rhv2-quiet") === "true";
    } catch {
      return false;
    }
  });
  function toggleQuiet() {
    const next = !quiet;
    setQuiet(next);
    try {
      localStorage.setItem("rhv2-quiet", String(next));
    } catch {}
  }
  const activePanel = [
    "editions",
    "guide",
    "glossary",
    "contents",
    "passages",
  ].includes(route.panel ?? "");
  function closeEvidence() {
    navigate({
      ...route,
      record: undefined,
      anchor: undefined,
      owner: undefined,
      label: undefined,
    });
    if (owner && anchorId)
      requestAnimationFrame(() =>
        marker(owner.id, anchorId)?.focus({ preventScroll: true }),
      );
  }
  function openExpansion(id: string) {
    const x = index.expansions.find((e) => e.id === id);
    if (!x) return;
    navigate({ section: x.section, expansion: id, pane: route.pane });
  }
  function closeExpansion() {
    const p = srcPage;
    const a = expAnchor;
    const beside = side;
    // Closing returns to the passage the expansion came from, even when the
    // reader has moved on to another section.
    const back = exp?.section ?? route.section;
    if (back !== route.section) scrolledSection.current = back;
    navigate({ section: back, pane: route.pane });
    if (p && a)
      requestAnimationFrame(() =>
        (beside ? revealMarker : scrollToTarget)(marker(p.id, a)),
      );
  }
  // The passage an expansion beside the paper belongs to keeps the reading
  // margin's bar, and its + Detail names the panel it controls.
  useLayoutEffect(() => {
    if (!sideExpansion || !srcPage || !expAnchor || !exp) return;
    const mark = marker(srcPage.id, expAnchor);
    const block = mark?.closest("p,li,blockquote");
    mark?.setAttribute("aria-expanded", "true");
    mark?.setAttribute("aria-controls", "expansion-" + exp.id);
    block?.classList.add("expansion-source");
    return () => {
      mark?.removeAttribute("aria-expanded");
      mark?.removeAttribute("aria-controls");
      block?.classList.remove("expansion-source");
    };
  }, [sideExpansion, srcPage, expAnchor, exp]);
  function showSource() {
    if (srcPage && expAnchor) revealMarker(marker(srcPage.id, expAnchor));
  }
  // Show the source once per opening, not again when the reader opens or
  // closes a paper note, or reads into another section, with it held open.
  const revealed = useRef<string | undefined>(undefined);
  useLayoutEffect(() => {
    if (!exp) revealed.current = undefined;
    if (!active || !sideExpansion || !srcPage || !expAnchor) return;
    if (revealed.current === exp.id) return;
    revealed.current = exp.id;
    if (!atSource || savedReadingPlace()) return;
    const page = srcPage;
    let pending = true;
    // A new deep link can open the expansion before the preceding paper
    // sections have settled. Recheck the source after fonts and reflow.
    const show = () => {
      if (pending) revealMarker(marker(page.id, expAnchor), false);
    };
    const stop = () => { pending = false; };
    const frame = requestAnimationFrame(show);
    const timer = window.setTimeout(() => {
      show();
      stop();
    }, 450);
    document.fonts.ready.then(show);
    const events = ["wheel", "touchmove", "pointerdown", "keydown"];
    for (const name of events)
      document.addEventListener(name, stop, { passive: true, capture: true });
    return () => {
      stop();
      cancelAnimationFrame(frame);
      clearTimeout(timer);
      for (const name of events) document.removeEventListener(name, stop, true);
    };
  }, [active, sideExpansion, srcPage, expAnchor, exp?.id, atSource]);
  function selectRecord(id: string, anchor: string) {
    if (!id) return;
    const found = index.rowLocations?.[id];
    const dest =
      found &&
      locate(index, found, { record: id, anchor: anchor || undefined });
    if (dest)
      navigate({
        ...dest,
        expansion: dest.expansion ?? route.expansion,
        pane: route.pane,
      });
  }
  useEffect(() => {
    document.title =
      (isFront
        ? "Rubinstein reader"
        : (section?.title ?? "Rubinstein reader")) + " · RH v2";
  }, [section?.title, isFront]);
  useLayoutEffect(() => {
    if (!page) return;
    const update = () => {
      for (const doc of [page, expPage])
        if (doc)
          for (const [id, g] of Object.entries(doc.anchors)) {
            const el = marker(doc.id, id);
            if (el) {
              const active = owner?.id === doc.id && anchorId === id;
              el.classList.toggle("has-expansion", g.expansions.length > 0);
              el.setAttribute("aria-pressed", String(active));
              el.toggleAttribute(
                "data-preview",
                !active && autoPick?.owner === doc.id && autoPick.anchor === id,
              );
            }
          }
    };
    update();
    const frame = requestAnimationFrame(update);
    return () => cancelAnimationFrame(frame);
  }, [page, expPage, owner?.id, anchorId, exp?.id, route.section, autoPick]);
  const shownExpansion = useRef<string | undefined>(undefined);
  useEffect(() => {
    if (route.format === "pdf") {
      shownExpansion.current = undefined;
      return;
    }
    if (!page || activePanel) return;
    let cancelled = false;
    // Wait for the inline insertion's layout effect before visiting a descendant.
    const frame = requestAnimationFrame(() =>
      requestAnimationFrame(() => {
        if (cancelled) return;
        const fresh = !!exp && shownExpansion.current !== exp.id;
        shownExpansion.current = exp?.id;
        if (savedReadingPlace()) return;
        if (route.label) {
          const label = route.label;
          const target =
            labelMarker(route.owner ?? (atSource && exp ? exp.id : page.id), label) ??
            (exp ? labelMarker(exp.id, label) : null);
          if (target) {
            target.setAttribute("tabindex", "-1");
            scrollToTarget(target);
          }
        } else if (anchorId && owner) {
          const el = marker(owner.id, anchorId);
          if (el) {
            const r = el.getBoundingClientRect();
            const panel = side && nested ? sidePanel.current : null;
            if (panel) {
              const view = panel.getBoundingClientRect();
              if (r.top < view.top + 60 || r.bottom > view.bottom - 30)
                panel.scrollTop +=
                  (r.top + r.bottom - view.top - view.bottom) / 2;
            } else if (r.top < 90 || r.bottom > innerHeight - 90) {
              el.scrollIntoView({ block: "center" });
            }
          }
        } else if (fresh) {
          // A newly opened expansion starts at its title. One held open keeps
          // its place while the paper moves underneath it.
          if (side) sidePanel.current?.scrollTo({ top: 0 });
          else
            document
              .querySelector<HTMLElement>("[data-expansion]")
              ?.scrollIntoView({ block: "start" });
        }
      }),
    );
    return () => {
      cancelled = true;
      cancelAnimationFrame(frame);
    };
  }, [page, expPage, route.format, route.label, anchorId, owner, exp, activePanel]);
  // Programmatic navigation lands at a section title; passive reading updates
  // the address in place without moving the manuscript or adding history.
  useLayoutEffect(() => {
    const scrolled = scrolledSection.current === route.section;
    if (scrolled) scrolledSection.current = undefined;
    if (
      scrolled ||
      !active ||
      !currentPaper ||
      route.format === "pdf" ||
      route.anchor ||
      route.record ||
      route.label ||
      (route.expansion && atSourceRef.current) ||
      route.panel
    )
      return;
    const paper = paperRef.current;
    if (!paper) return;
    let preserve = true;
    settlingSection.current = true;
    const release = () => {
      preserve = false;
      settlingSection.current = false;
    };
    const land = () => {
      if (preserve && !savedReadingPlace()) visitSection(route.section);
    };
    land();
    // Math and webfonts in preceding sections can move a recent destination.
    // The donor keeps it on the reading line until the layout settles or the
    // reader starts to scroll, whichever happens first.
    const frame = requestAnimationFrame(land);
    document.fonts.ready.then(land);
    const timer = window.setTimeout(() => {
      land();
      release();
    }, 450);
    for (const name of ["wheel", "touchmove", "pointerdown", "keydown"])
      paper.addEventListener(name, release, { passive: true });
    return () => {
      release();
      cancelAnimationFrame(frame);
      clearTimeout(timer);
      for (const name of ["wheel", "touchmove", "pointerdown", "keydown"])
        paper.removeEventListener(name, release);
    };
  }, [active, currentPaper, route.section, route.format]);
  useEffect(() => {
    const paper = paperRef.current;
    if (!paper || !currentPaper) return;
    let frame = 0;
    function followSection() {
      frame = 0;
      const address = readRoute(location.hash);
      if (
        !paper?.offsetParent ||
        settlingSection.current ||
        retainingManuscriptPlace(paper) ||
        address.section !== route.section ||
        (location.hash && !location.hash.startsWith("#/read/")) ||
        address.anchor ||
        address.record ||
        (address.expansion && !sideRef.current) ||
        address.label ||
        address.panel ||
        address.format ||
        tour.running() ||
        document.querySelector("dialog[open]")
      )
        return;
      const id = visibleSection(paper);
      if (id && id !== route.section) {
        scrolledSection.current = id;
        onReadingSection(id);
      }
    }
    const moved = () => {
      if (!frame) frame = requestAnimationFrame(followSection);
    };
    paper.addEventListener("scroll", moved, { passive: true });
    return () => {
      cancelAnimationFrame(frame);
      paper.removeEventListener("scroll", moved);
    };
  }, [route, currentPaper, onReadingSection]);
  const dockPositions = useRef<{
    passage: string;
    byTab: Partial<Record<Pane, { dock: number; annotation: number }>>;
  } | undefined>(undefined);
  function changePane(next: Pane) {
    const current =
      route.anchor || !autoRoute ? route : { ...autoRoute, panel: route.panel };
    const destination = { ...current, pane: next };
    if (small || tour.running()) return navigate(destination);
    if (next === pane && current === route) return;

    const passage = JSON.stringify([
      current.section, current.owner, current.anchor, current.record, current.label, current.expansion,
    ]);
    if (dockPositions.current?.passage !== passage)
      dockPositions.current = { passage, byTab: {} };
    const positions = dockPositions.current;
    const place = captureReadingPlace();
    positions.byTab[pane] = { dock: place.dock, annotation: place.annotation };
    navigate(destination);
    if (place.hash === location.hash) return;

    const offset = positions.byTab[next] ?? { dock: 0, annotation: 0 };
    history.replaceState({
      ...history.state,
      rhReading: { ...place, ...offset, hash: location.hash },
    }, "");
  }
  useEffect(() => {
    const onNumber = (event: KeyboardEvent) => {
      if (
        event.defaultPrevented ||
        event.metaKey ||
        event.ctrlKey ||
        event.altKey ||
        !paperRef.current?.offsetParent ||
        tour.running() ||
        !(event.key >= "1" && event.key <= "4" && event.key.length === 1)
      )
        return;
      const modal = document.querySelector("dialog[open]:not(.dock-sheet)");
      if (
        modal ||
        (event.target instanceof Element &&
          event.target.closest(
            "input,textarea,select,[contenteditable],[role=slider],.m-diagram,.lg,.map-canvas,.lean-view__source",
          ))
      )
        return;
      event.preventDefault();
      const next = paneTabs[Number(event.key) - 1][0];
      changePane(next);
      if (event.target instanceof Element)
        event.target.closest('[role="tablist"]')
          ?.querySelector<HTMLElement>(`[data-dock-tab="${next}"]`)
          ?.focus({ preventScroll: true });
    };
    window.addEventListener("keydown", onNumber);
    return () => window.removeEventListener("keydown", onNumber);
  });
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (
        e.key !== "Escape" ||
        activePanel ||
        document.querySelector("dialog[open]")
      )
        return;
      if (group) closeEvidence();
      else if (holdOverview) setHoldOverview(false);
      else if (exp) closeExpansion();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });
  function keepExpansion(dest: Route): Route {
    if (!sideExpansion || dest.expansion || dest.format) return dest;
    return {
      ...dest,
      owner: dest.owner ?? (dest.label ? dest.section : undefined),
      expansion: exp?.id,
      pane: dest.pane ?? route.pane,
    };
  }
  function follow(e: MouseEvent) {
    if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const element = e.target instanceof Element ? e.target : null;
    const a = element?.closest<HTMLAnchorElement>("a");
    if (a?.dataset.leanName) {
      e.preventDefault();
      location.hash = leanHref(
        a.dataset.leanName,
        Number(a.dataset.leanLine) || undefined,
      );
      return;
    }
    if (a?.dataset.targetKind && a.dataset.targetId) {
      const kind = a.dataset.targetKind;
      if (kind === "section" || kind === "expansion") {
        const dest = locate(
          index,
          { kind, id: a.dataset.targetId },
          { label: a.dataset.label },
        );
        if (dest) {
          e.preventDefault();
          navigate(keepExpansion(dest));
          return;
        }
      }
    }
    const link = a?.getAttribute("href");
    if (sideExpansion && a && !a.target && link?.startsWith("#/read/")) {
      const [path, search] = link.split("?");
      const args = new URLSearchParams(search);
      const dest = keepExpansion(readRoute(link));
      if (!args.has("expansion") && dest.expansion) {
        // Keep inspector parameters such as lean and leanLine on raw links.
        for (const key of ["owner", "expansion", "pane"] as const) {
          const value = dest[key];
          if (value && !args.has(key)) args.set(key, value);
        }
        e.preventDefault();
        location.hash = path + "?" + args;
      }
      return;
    }
    const mark = element?.closest<HTMLElement>("[data-anchor]");
    const doc = mark?.closest<HTMLElement>("[data-document]")?.dataset.document;
    if (mark && doc) {
      const source = doc === expPage?.id ? expPage : manuscript?.pages[doc];
      const key = mark.dataset.anchor!;
      const g = source?.anchors[key];
      if (!g) return;
      if (g.expansions.length === 1 && !g.records.length) {
        // Beside the paper, the + Detail that opened an expansion closes it.
        if (
          side &&
          g.expansions[0] === exp?.id &&
          doc === srcPage?.id &&
          key === expAnchor
        )
          closeExpansion();
        else openExpansion(g.expansions[0]);
        return;
      }
      captureSelection(mark, key);
      navigate({
        section: doc === expPage?.id ? section!.id : doc,
        expansion:
          doc === expPage?.id || sideExpansion ? route.expansion : undefined,
        pane: route.pane,
        owner: doc,
        anchor: key,
        record: g.records[0],
      });
    }
  }
  function setAuto() {
    setHoldOverview(false);
    if (anchorId) closeEvidence();
  }
  function setManual() {
    if (autoRoute) navigate(autoRoute);
    else setHoldOverview(true);
  }
  useEffect(() => {
    const held = owner && anchorId
      ? { owner: owner.id, anchor: anchorId }
      : exp && expAnchor && srcPage && atSource
        ? { owner: srcPage.id, anchor: expAnchor }
        : null;
    const focus = held ?? autoPick;
    const block = focus ? marker(focus.owner, focus.anchor) : null;
    const p = block?.closest("p,li,blockquote");
    const active = focus?.anchor;
    const scope = block?.closest("[data-document]");
    if (!active || !scope) return;
    const key = CSS.escape(active);
    const selector = `[data-topic-anchor="${key}"], [data-topic-anchors~="${key}"]`;
    let words: Element[] = [];
    p?.classList.add("reading-subject");
    const tintSource = () => {
      const next = Array.from(scope.querySelectorAll(selector));
      words.forEach((el) => {
        if (!next.includes(el)) el.removeAttribute("data-reading");
      });
      words = next;
      words.forEach((el) =>
        el.setAttribute("data-reading", held ? "pinned" : "following"),
      );
      // Without painted words, tint a short block while preserving the
      // measure of long paragraphs.
      if (p) {
        const short =
          p.getBoundingClientRect().height <=
          3.2 * (parseFloat(getComputedStyle(p).lineHeight) || 28);
        p.classList.toggle("reading-block-wash", !words.length && short);
      }
    };
    tintSource();
    // A direct link can select the passage before the topic data has painted
    // its word spans. Carry the focus onto those spans as soon as they exist.
    const observer = new MutationObserver(tintSource);
    observer.observe(scope, {
      childList: true,
      subtree: true,
      attributeFilter: ["data-topic-anchor", "data-topic-anchors"],
    });
    return () => {
      observer.disconnect();
      p?.classList.remove("reading-subject", "reading-block-wash");
      words.forEach((el) => el.removeAttribute("data-reading"));
    };
  }, [autoPick, anchorId, owner, exp, expAnchor, srcPage, atSource]);
  useLayoutEffect(() => {
    const place = savedReadingPlace();
    if (!place || !currentPaper || (exp && !expPage)) return;
    if (active) return restoreReadingPlace(place);
  }, [active, route, currentPaper, exp, expPage]);
  const openModal = (panel: string) => navigate({ ...route, panel });
  const selected = group && owner && (
    <EvidencePane
      index={index}
      tab={pane}
      route={{ ...route, anchor: anchorId }}
      page={owner}
      group={group}
      onExpand={openExpansion}
      onClose={closeEvidence}
      onRecord={selectRecord}
    />
  );
  const autoPanel = autoRoute && autoGroup && autoPage && (
    <EvidencePane
      index={index}
      tab={pane}
      route={autoRoute}
      page={autoPage}
      group={autoGroup}
      onExpand={openExpansion}
      onClose={setManual}
      onRecord={selectRecord}
      preview
    />
  );
  const mobileDock = small && !!route.pane && !activePanel;
  const dockBody =
    selected ||
    autoPanel ||
    (section && (
      <Summary
        index={index}
        section={section}
        page={page}
        pane={pane}
        showContents={!wide}
        exps={index.expansions.filter((e) => e.section === section.id)}
        onExpand={openExpansion}
        route={atSource ? route : { ...route, expansion: undefined }}
      />
    ));
  return (
    <>
      <a
        className="skip"
        href="#paper"
        onClick={(e) => {
          e.preventDefault();
          document.getElementById("paper")?.focus();
        }}
      >
        Skip to paper
      </a>
      <main
        ref={readerRef}
        className="read reader reader--follow"
        data-mobile-dock={mobileDock ? "" : undefined}
        data-quiet={quiet ? "" : undefined}
        data-contents={contentsRail ? "" : undefined}
        data-columns={columns ? "" : undefined}
        onClick={follow}
      >
        {wide && (
          <aside
            id="contents-rail"
            className="reader-contents-rail"
            aria-label="Contents and topics"
            hidden={!contentsOpen}
          >
            <Contents index={index} route={route} />
          </aside>
        )}
        <article
          className="paper-column reader__paper"
          id="paper"
          ref={paperRef}
          data-reader-scroll="paper"
          aria-label="Manuscript"
          tabIndex={-1}
        >
          <div className="paper-tools">
            <div className="paper-views">
              <PaneTabs
                pane={pane}
                onChange={changePane}
                panelId={small ? "mobile-companion" : "desktop-companion"}
              />
              <DockMode
                manual={!!anchorId || holdOverview}
                auto={setAuto}
                hold={setManual}
              />
            </div>
            <div className="paper-toolbar">
              <button
                className="mobile-contents"
                aria-label="Contents and topics"
                aria-controls={wide ? "contents-rail" : undefined}
                aria-expanded={wide ? contentsOpen : undefined}
                onClick={() => {
                  if (wide) setContentsOpen((open) => !open);
                  else openModal("contents");
                }}
              >
                {/* The Library reader's Sections glyph (site/src/reader/ReaderPage.tsx). */}
                <svg
                  viewBox="0 0 16 16"
                  width="14"
                  height="14"
                  aria-hidden="true"
                >
                  <path
                    d="M2.5 4h11M2.5 8h11M2.5 12h7"
                    stroke="currentColor"
                    strokeWidth="1.4"
                    strokeLinecap="round"
                  />
                </svg>
                <span className="contents-word">Contents</span>
                <span className="toolbar-extra">&nbsp;and topics</span>
              </button>
              <div className="edition-controls" aria-label="Paper format">
                <a
                  href={href({
                    ...route,
                    format: undefined,
                    expansion: route.expansion ?? pdfExpansion?.id,
                  })}
                  aria-current={route.format !== "pdf" ? "page" : undefined}
                >
                  Text
                </a>
                <a
                  href={href({ ...route, format: "pdf" })}
                  aria-current={route.format === "pdf" ? "page" : undefined}
                >
                  PDF
                </a>
              </div>
              {entry?.pages && (
                <a
                  className="pages"
                  href={pdfPage(index.documents.short, entry.pages)}
                  target="_blank"
                  rel="noopener"
                  aria-label={"Short-edition PDF, " + entry.pages}
                >
                  {entry.pages
                    .replace("pages ", "pp. ")
                    .replace("page ", "p. ")
                    .replace(" to ", "–")}{" "}
                  ↗
                </a>
              )}
              <PassageSteps
                current={
                  owner && anchorId
                    ? { owner: owner.id, anchor: anchorId }
                    : autoPick
                }
                count={
                  Object.keys(page?.anchors ?? {}).length +
                  Object.keys(expPage?.anchors ?? {}).length
                }
                disabled={!section || !!activePanel || route.format === "pdf"}
                onPick={(pick) => {
                  if (!section) return;
                  const target =
                    pick.owner === expPage?.id
                      ? expPage
                      : manuscript?.pages[pick.owner];
                  navigate({
                    section:
                      pick.owner === expPage?.id ? section.id : pick.owner,
                    expansion:
                      pick.owner === expPage?.id || sideExpansion
                        ? exp?.id
                        : undefined,
                    pane: route.pane,
                    owner: pick.owner,
                    anchor: pick.anchor,
                    record: target?.anchors[pick.anchor]?.records[0],
                  });
                }}
              />
              <button
                aria-pressed={quiet}
                className="quiet"
                onClick={toggleQuiet}
              >
                <span className="toggle" aria-hidden="true" />
                Quiet<span className="toolbar-extra"> reading</span>
              </button>
            </div>
          </div>
          {route.format === "pdf" ? (
            <div className="pdf-sheet">
              <a
                href={pdfAddress}
                target="_blank"
                rel="noopener"
              >
                Open the {pdfTitle} ↗
              </a>
              <object
                data={pdfAddress}
                type="application/pdf"
                aria-label={pdfTitle}
              >
                <a href={pdfDocument}>Download the {pdfTitle}</a>
              </object>
            </div>
          ) : !entry ? (
            <>
              <h1>Section unavailable</h1>
              <a href={href(front)}>Return to the title page</a>
            </>
          ) : (
            <>
              <section
                data-manuscript-part="front"
                aria-label="Title and abstract"
              >
                <header className="title-page">
                  <h1>{index.title}</h1>
                  <p className="byline">
                    Original outline by <strong>Michael O. Rubinstein</strong>
                    <br />
                    <span className="edition-credit">
                      Independent reading edition by Will Cook ·{" "}
                    </span>
                    <a href={statusUrl} target="_blank" rel="noopener">
                      What has been verified? <OutGlyph />
                    </a>
                  </p>
                  <ul className="howto" aria-label="How to move around">
                    <li>
                      <button
                        type="button"
                        className="control howto__tour"
                        onClick={tour.start}
                      >
                        <span className="howto__mark" aria-hidden="true">
                          ?
                        </span>{" "}
                        Show me around
                      </button>
                    </li>
                    <li className="howto__desk">
                      <kbd>←</kbd> <kbd>→</kbd> move between passages
                    </li>
                    <li>
                      <b>Select</b> a passage to hold its notes
                    </li>
                    <li className="howto__desk">
                      <kbd>1</kbd>–<kbd>4</kbd> change pane
                    </li>
                    <li className="howto__desk">
                      <kbd>/</kbd> search
                    </li>
                    <li className="howto__desk">
                      <kbd>Esc</kbd> follow reading
                    </li>
                  </ul>
                  <div className="abstract">
                    <h2>Abstract</h2>
                    {abstract ? (
                      <Paper page={abstract} index={index} />
                    ) : (
                      <p role="status">
                        {manuscript?.errors.front ?? "Opening the abstract…"}
                      </p>
                    )}
                  </div>
                </header>
              </section>
              {index.sections
                .slice(1)
                .filter(
                  ({ id }) =>
                    manuscript.pages[id] ||
                    manuscript.errors[id] ||
                    route.section === id,
                )
                .map((part) => (
                  <section
                    className="manuscript-part"
                    data-manuscript-part={part.id}
                    key={part.id}
                    aria-label={part.title}
                  >
                    {manuscript.pages[part.id] ? (
                      <Paper page={manuscript.pages[part.id]} index={index} />
                    ) : (
                      <p role="status">
                        {manuscript.errors[part.id] ?? "Opening this section…"}
                      </p>
                    )}
                  </section>
                ))}
              {route.label && !anchorId && !activePanel && page && (
                <ComparisonLinks
                  inPaper
                  owner={route.owner ?? (atSource && exp ? exp.id : page.id)}
                  label={route.label}
                />
              )}
              {active &&
                !small &&
                !quiet &&
                !holdOverview &&
                !exp &&
                !activePanel &&
                route.format !== "pdf" && (
                  <MarginDetail
                    pages={manuscript.pages}
                    index={index}
                    pick={
                      owner && anchorId
                        ? { owner: owner.id, anchor: anchorId }
                        : autoPick
                    }
                    pinned={!!anchorId}
                    onOpen={openExpansion}
                  />
                )}
              {exp && srcPage && expAnchor && !side && (
                <Insertion page={srcPage} anchor={expAnchor} kind="expansion">
                  <ExpansionBody
                    exp={exp}
                    page={expPage}
                    error={expFile?.error}
                    index={index}
                    onClose={closeExpansion}
                  >
                    {small &&
                      !mobileDock &&
                      nested &&
                      selected &&
                      expPage &&
                      anchorId && (
                        <Insertion
                          page={expPage}
                          anchor={anchorId}
                          kind="evidence"
                        >
                          {selected}
                        </Insertion>
                      )}
                  </ExpansionBody>
                </Insertion>
              )}
              {small &&
                !mobileDock &&
                !nested &&
                selected &&
                owner &&
                anchorId && (
                  <Insertion page={owner} anchor={anchorId} kind="evidence">
                    {selected}
                  </Insertion>
                )}
              <footer className="site-footer">
                <SourceLinks />
              </footer>
            </>
          )}
        </article>
        {!small && (
          <aside
            ref={railRef}
            className="right-rail"
            aria-label="Reading margin"
            data-expansion-side={sideExpansion ? "" : undefined}
            data-columns={columns ? "" : undefined}
          >
            {columns ? (
              <PaperSplit
                key="columns"
                layout="columns"
                paperMinimum={columnMinimum.paper}
                companionMinimum={
                  columnMinimum.expansion + columnMinimum.companion
                }
              />
            ) : (
              <PaperSplit key="pair" />
            )}
            {sideExpansion && exp && srcPage && expAnchor && (
              <div
                ref={sidePanel}
                className="rail-expansion"
                data-reader-scroll="expansion"
              >
                <ExpansionBody
                  exp={exp}
                  page={expPage}
                  error={expFile?.error}
                  index={index}
                  onClose={closeExpansion}
                  onSource={showSource}
                />
              </div>
            )}
            <div
              className="pane-scroll"
              id="desktop-companion"
              data-reader-scroll="dock"
              role="tabpanel"
              aria-label={pane + " for the passage"}
            >
              {dockBody}
            </div>
          </aside>
        )}
      </main>
      {mobileDock && (
        <Modal
          title="Passage companion"
          placement="sheet"
          className={"dock-sheet dock-sheet--" + pane}
          onClose={() => {
            if (!tour.running()) navigate({ ...route, pane: undefined });
          }}
        >
          <PaneTabs
            pane={pane}
            onChange={changePane}
            panelId="mobile-companion"
          />
          <div
            id="mobile-companion"
            className="pane-scroll"
            data-reader-scroll="dock"
            role="tabpanel"
            aria-label={pane + " for the passage"}
          >
            {dockBody}
          </div>
        </Modal>
      )}
      {activePanel && (
        <Modal
          title={
            route.panel === "contents"
              ? "Contents and topics"
              : route.panel === "passages"
                ? "Passages in this section"
                : route.panel === "editions"
                  ? "Editions and sources"
                  : "Reading guide"
          }
          placement={route.panel === "contents" ? "side-start" : "side-end"}
          onClose={() => navigate(popoverClosed(route))}
        >
          {route.panel === "contents" ? (
            <>
              <div className="contents-tools">
                <button
                  className="quiet contents-quiet"
                  aria-pressed={quiet}
                  onClick={toggleQuiet}
                >
                  <span className="toggle" aria-hidden="true" />
                  Quiet reading
                </button>
                <a href={href({ ...route, panel: "passages" })}>
                  Browse this section’s notes and expansions →
                </a>
              </div>
              <Contents index={index} route={route} />
            </>
          ) : route.panel === "passages" && page ? (
            <PassageIndex index={index} page={page} />
          ) : route.panel === "editions" ? (
            <>
              <Editions index={index} section={route.section} />
              <a className="archive-entry" href="#archive">
                Explore the full editorial record →
              </a>
              <SourceLinks />
            </>
          ) : (
            <Suspense fallback={<p role="status">Opening guide…</p>}>
              <Guide index={index} route={route} />
            </Suspense>
          )}
        </Modal>
      )}
    </>
  );
}
function currentView(hash: string): "map" | "archive" | "questions" | "paper" {
  if (/^#questions(?:[/?]|$)/.test(hash)) return "questions";
  if (/^#map(?:[/?]|$)/.test(hash)) return "map";
  if (/^#archive(?:[/?]|$)/.test(hash)) return "archive";
  return "paper";
}
export function App() {
  const state = useFile<Index>("./data/reader.json");
  const [view, setView] = useState(() => currentView(location.hash));
  const last = useRef({
    route: readRoute(location.hash),
    place: captureReadingPlace(),
  });
  const [route, setRoute] = useState(last.current.route);
  const returning = useRef(false);
  const [search, setSearch] = useState<{
    hash: string;
    opener: HTMLElement | null;
  } | null>(null);
  const tourSearchOrigin = useRef<ReturnType<typeof captureReadingPlace> | undefined>(undefined);
  const openSearch = (opener: HTMLElement | null) => {
    const hash = location.hash;
    setSearch((open) => open ?? { hash, opener });
  };
  const tourState = useTour();
  useEffect(() => {
    if (view !== "paper")
      document.title =
        (view === "map"
          ? "Proof maps"
          : view === "questions"
            ? "Questions"
            : "Full editorial record") + " · RH v2";
  }, [view]);
  useEffect(() => {
    const sync = (event: HashChangeEvent) => {
      const oldHash = new URL(event.oldURL).hash;
      const oldView = currentView(oldHash);
      const nextView = currentView(location.hash);
      const origin = tourSearchOrigin.current;
      tourSearchOrigin.current = undefined;
      if (nextView !== "paper" && oldView === "paper") {
        last.current = {
          route: popoverClosed(readRoute(oldHash)),
          place: origin?.hash === oldHash ? origin : captureReadingPlace(oldHash),
        };
        window.scrollTo(0, 0);
      }
      setView(nextView);
      setSearch((open) => (open?.hash === location.hash ? open : null));
      if (nextView === "paper") {
        const next = readRoute(location.hash);
        if (
          oldView !== "paper" &&
          returning.current &&
          href(next) === href(last.current.route)
        ) {
          history.replaceState(
            {
              ...history.state,
              rhReading: { ...last.current.place, hash: location.hash },
            },
            "",
          );
        }
        setRoute(next);
        returning.current = false;
      } else if (oldView !== nextView) window.scrollTo(0, 0);
    };
    function shortcut(e: KeyboardEvent) {
      if (
        e.key === "?" &&
        !e.ctrlKey &&
        !e.metaKey &&
        !e.altKey &&
        !document.querySelector("dialog[open]:not(.dock-sheet)") &&
        !(
          e.target instanceof Element &&
          e.target.closest("input,select,textarea,[contenteditable]")
        )
      ) {
        e.preventDefault();
        tour.start();
        return;
      }

      const editable =
        e.target instanceof Element &&
        e.target.closest("input,select,textarea,[contenteditable]");
      if (
        ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") ||
        (e.key === "/" &&
          !editable &&
          !e.altKey &&
          !e.ctrlKey &&
          !e.metaKey &&
          !document.querySelector("dialog[open]"))
      ) {
        e.preventDefault();
        const focus = document.activeElement;
        openSearch(focus instanceof HTMLElement ? focus : null);
      }
    }
    window.addEventListener("hashchange", sync);
    window.addEventListener("keydown", shortcut);
    return () => {
      window.removeEventListener("hashchange", sync);
      window.removeEventListener("keydown", shortcut);
    };
  }, []);
  const paper = view === "paper";
  const back = () => {
    returning.current = true;
    navigate(last.current.route);
  };
  return (
    <>
      <Header
        onReturn={back}
        route={paper ? route : last.current.route}
        view={view}
        onSearch={openSearch}
      />
      {state?.value ? (
        <div className="paper-workspace" hidden={!paper}>
          <Reader
            active={paper}
            index={state.value}
            onReadingSection={(id) => {
              const next = { ...readRoute(location.hash), section: id };
              history.replaceState(history.state, "", href(next));
              setRoute(next);
            }}
            route={paper ? route : { ...popoverClosed(route), pane: undefined }}
          />
        </div>
      ) : (
        paper && (
          <main className="loading">
            <h1>Rubinstein reader</h1>
            <p role="status">{state?.error ?? "Opening the short edition…"}</p>
            {state?.error && <a href={repo}>Open the source repository</a>}
          </main>
        )
      )}
      {!paper && (
        <Suspense
          fallback={
            <p role="status" className="loading">
              {view === "archive"
                ? "Opening the full record…"
                : view === "questions"
                  ? "Opening questions…"
                  : "Opening the maps…"}
            </p>
          }
        >
          {view === "archive" ? (
            <ArchiveView onClose={back} />
          ) : view === "questions" ? (
            state?.value && <Questions index={state.value} onClose={back} />
          ) : (
            <MapView onClose={back} />
          )}
        </Suspense>
      )}
      {tourState.running && (
        <Suspense fallback={null}>
          <Tour paused={search !== null} />
        </Suspense>
      )}
      <Suspense fallback={null}>
        <LeanSourceLayer />
      </Suspense>
      {search && state?.value && (
        <Suspense fallback={null}>
          <Search
            opener={search.opener}
            readingHash={tour.readingHash()}
            onClose={() => setSearch(null)}
            onChoose={(hash) => { tourSearchOrigin.current = tour.follow(hash); }}
          />
        </Suspense>
      )}
      <div
        id="announcer"
        className="sr-only"
        role="status"
        aria-live="polite"
      />
    </>
  );
}
