// WalkingLean's declaration stack keeps paper navigation independent of source navigation.
// The exact line renderer and authored notes also power the full source viewer.
import { useLayoutEffect, useRef, useState } from "react";
import { leanHref } from "./route";
import {
  LeanCode,
  Prose,
  prepareSource,
  ReadingNote,
  useLeanSource,
  type Module,
} from "./sourceParts";
import "./lean.css";

interface Props {
  name: string;
  line?: number;
  lines?: readonly number[];
  pinnedPath?: string;
}

function SourceExcerpt({
  name,
  line,
  lines: citedLines,
  mod,
  revision,
  onWalk,
  scroll,
}: Props & {
  mod: Module;
  revision: string;
  onWalk: (name: string) => void;
  scroll?: number;
}) {
  const decl = mod.declarations[name];
  const { lines, syntax, linked } = prepareSource(mod);
  const citedStart = citedLines?.[0] ?? decl.lines[0];
  const citedEnd = citedLines?.[1] ?? citedStart;
  const requested = line ?? citedStart;
  const initial =
    requested >= 1 && requested <= lines.length ? requested : decl.lines[0];
  const [selected, setSelected] = useState(initial);
  const span = decl.declarationLines ?? decl.lines;
  const first = Math.min(
    initial,
    span[0],
    citedStart,
    ...decl.notes.map((note) => note.lines[0]),
  );
  const last = Math.max(
    initial,
    span[1],
    citedEnd,
    ...decl.notes.map((note) => note.lines[1]),
  );
  const source = useRef<HTMLDivElement>(null);
  const notes = decl.notes;
  useLayoutEffect(() => {
    const block = source.current;
    if (!block) return;
    if (scroll !== undefined) {
      block.scrollTop = scroll;
      return;
    }
    const line = block.querySelector<HTMLElement>(".is-active");
    if (!line) return;
    const end = block.getBoundingClientRect().bottom;
    if (line.getBoundingClientRect().bottom > end)
      block.scrollTop =
        line.getBoundingClientRect().top - block.getBoundingClientRect().top;
  }, [scroll]);
  const sourceURL =
    "https://github.com/lsernau/grh-lean/blob/" +
    revision +
    "/grh/src/" +
    mod.path +
    "#L" +
    selected +
    (selected === citedStart && citedEnd > citedStart ? "-L" + citedEnd : "");
  return (
    <>
      <div
        className="inline-lean__source"
        data-single-line={first === last ? "" : undefined}
        ref={source}
        tabIndex={0}
        role="region"
        aria-label={"Lean source for " + name}
      >
        {lines.slice(first - 1, last).map((text, i) => {
          const n = first + i;
          return (
            <div key={n}>
              {notes
                .filter((note) => note.lines[0] === n)
                .map((note) => (
                  <ReadingNote key={note.id} note={note} />
                ))}
              <div
                className={
                  "lean-view__line" +
                  (n >= citedStart && n <= citedEnd ? " is-cited" : "") +
                  (n === selected ? " is-active" : "")
                }
                data-inline-line={n}
                data-lean-line={n}
              >
                <button
                  type="button"
                  className="lean-view__line-number"
                  aria-label={"Select source line " + n}
                  aria-pressed={n === selected}
                  onClick={() => setSelected(n)}
                >
                  {n}
                </button>
                <LeanCode
                  line={syntax[n - 1]}
                  indent={text.match(/^\s*/)?.[0] ?? ""}
                  refs={linked.get(n) ?? []}
                  onWalk={onWalk}
                />
              </div>
            </div>
          );
        })}
      </div>
      {/* The declaration's name is already in the code above; its summary is
          the plain explanation, so it reads directly under the lines. */}
      {decl.summary && (
        <p className="inline-lean__summary">
          <Prose value={decl.summary} />
        </p>
      )}
      <footer className="inline-lean__foot">
        <a
          data-open-lean
          className="inline-lean__open"
          href={leanHref(name, selected)}
          aria-label="Open Lean source"
        >
          Open Lean source →
        </a>
        <details className="inline-lean__pin">
          <summary>Pinned file</summary>
          <a
            href={sourceURL}
            target="_blank"
            rel="noreferrer"
            aria-label={`${mod.path} line ${selected} at revision ${revision.slice(0, 8)} on GitHub`}
          >
            <code>
              {mod.path}:{selected}
            </code>{" "}
            · {revision.slice(0, 8)} ↗
          </a>
        </details>
      </footer>
    </>
  );
}

type Walk = { root: string; path: string[]; scroll?: number };

function WalkingLean({ name, line, lines, pinnedPath }: Props) {
  const root = [location.hash, name, line, ...(lines ?? [])].join(":");
  function readWalk(): Walk {
    const saved = history.state?.rhLeanWalk as Walk | undefined;
    return saved?.root === root ? saved : { root, path: [] };
  }
  const [walk, setWalk] = useState(readWalk);
  const cell = useRef<HTMLElement>(null);
  const here = walk.path.at(-1) ?? name;
  const source = useLeanSource(here, walk.path.length ? undefined : pinnedPath);
  useLayoutEffect(() => {
    const restore = () => setWalk(readWalk());
    window.addEventListener("popstate", restore);
    return () => window.removeEventListener("popstate", restore);
  }, [root]);

  function follow(next: string) {
    if (next === here) return;
    const scroll = cell.current?.querySelector(
      ".inline-lean__source",
    )?.scrollTop;
    history.replaceState(
      { ...history.state, rhLeanWalk: { ...walk, scroll } },
      "",
    );
    const step = { root, path: [...walk.path, next] };
    history.pushState({ ...history.state, rhLeanWalk: step }, "");
    setWalk(step);
  }
  return (
    <section
      className="inline-lean"
      ref={cell}
      data-inline-lean={here}
      aria-label="Annotated Lean declaration"
    >
      {walk.path.length > 0 && (
        <button
          type="button"
          className="inline-lean__back"
          onClick={() => history.back()}
        >
          ← Back to {(walk.path.at(-2) ?? name).split(".").at(-1)}
        </button>
      )}
      {source.name && source.mod && source.revision ? (
        <SourceExcerpt
          key={source.name}
          name={source.name}
          line={walk.path.length ? undefined : line}
          lines={walk.path.length ? undefined : lines}
          mod={source.mod}
          revision={source.revision}
          onWalk={follow}
          scroll={walk.scroll}
        />
      ) : (
        <p role="status">{source.error || "Opening the pinned Lean source…"}</p>
      )}
    </section>
  );
}

export default function InlineLean(props: Props) {
  return (
    <WalkingLean
      key={[props.name, props.line, ...(props.lines ?? [])].join(":")}
      {...props}
    />
  );
}
