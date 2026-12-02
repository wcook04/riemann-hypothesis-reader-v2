// WalkingLean's declaration stack keeps paper navigation independent of source navigation.
// The exact line renderer and authored notes also power the full source viewer.
import { useMemo, useState } from "react";
import { leanHref } from "./route";
import {
  LeanCode,
  Prose,
  ReadingNote,
  useLeanSource,
  type Module,
} from "./sourceParts";
import { tokenize, tokenLines } from "./tokenize";
import "./lean.css";

interface Props {
  name: string;
  line?: number;
  lines?: readonly number[];
}
const WINDOW = 7;

function SourceExcerpt({
  name,
  line,
  lines: citedLines,
  mod,
  revision,
  onWalk,
}: Props & {
  mod: Module;
  revision: string;
  onWalk: (name: string) => void;
}) {
  const decl = mod.declarations[name];
  const lines = useMemo(() => mod.source.replace(/\n$/, "").split("\n"), [mod]);
  const syntax = useMemo(() => tokenLines(tokenize(mod.source)), [mod]);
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
  const finalStart = Math.max(first, last - WINDOW + 1);
  const [start, setStart] = useState(
    Math.min(finalStart, Math.max(first, initial - 1)),
  );
  const stop = Math.min(last, start + WINDOW - 1);
  const notes = decl.notes.filter(
    (note) => note.lines[1] >= start && note.lines[0] <= stop,
  );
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
      <header className="inline-lean__heading">
        <span>{decl.title || "Lean declaration"}</span>
        <code>{name}</code>
      </header>
      <div
        className="inline-lean__source"
        aria-label={"Lean source for " + name}
      >
        {lines.slice(start - 1, stop).map((text, i) => {
          const n = start + i;
          return (
            <div key={n}>
              {notes
                .filter((note) => Math.max(start, note.lines[0]) === n)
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
                  refs={mod.references.filter((r) => r.line === n)}
                  onWalk={onWalk}
                />
              </div>
            </div>
          );
        })}
      </div>
      {decl.summary && (
        <details className="inline-lean__about">
          <summary>About this declaration</summary>
          <p className="inline-lean__summary">
            <Prose value={decl.summary} />
          </p>
        </details>
      )}
      {last - first + 1 > WINDOW && (
        <div className="inline-lean__lines">
          {start > first && (
            <button
              type="button"
              onClick={() => setStart((at) => Math.max(first, at - WINDOW))}
            >
              Earlier lines
            </button>
          )}
          {stop < last && (
            <button
              type="button"
              onClick={() =>
                setStart((at) => Math.min(finalStart, at + WINDOW))
              }
            >
              More lines
            </button>
          )}
        </div>
      )}
      <footer className="inline-lean__foot">
        <a data-open-lean href={leanHref(name, selected)}>
          Read annotated Lean
        </a>
        <a
          href={sourceURL}
          aria-label={`Lean source · ${mod.path.split("/").at(-1)}:${selected}`}
          target="_blank"
          rel="noreferrer"
          title={mod.path + " at " + revision}
        >
          {mod.path.split("/").at(-1)}:{selected} ↗
        </a>
      </footer>
    </>
  );
}

function WalkingLean({ name, line, lines }: Props) {
  const [path, setPath] = useState<string[]>([]);
  const here = path.at(-1) ?? name;
  const source = useLeanSource(here);
  return (
    <section
      className="inline-lean"
      data-inline-lean={here}
      aria-label="Annotated Lean excerpt"
    >
      {path.length > 0 && (
        <button
          type="button"
          className="inline-lean__back"
          onClick={() => setPath((p) => p.slice(0, -1))}
        >
          ← Back to {(path.at(-2) ?? name).split(".").at(-1)}
        </button>
      )}
      {source.name && source.mod && source.revision ? (
        <SourceExcerpt
          key={source.name}
          name={source.name}
          line={path.length ? undefined : line}
          lines={path.length ? undefined : lines}
          mod={source.mod}
          revision={source.revision}
          onWalk={(next) => setPath((p) => [...p, next])}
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
