import {
  Fragment,
  useCallback,
  useEffect,
  useMemo,
  useState,
  useSyncExternalStore,
} from "react";
import { useFile } from "../api";
import { Modal } from "../Modal";
import MathSnippet from "../search/MathSnippet";
import { href } from "../navigation";
import { address } from "../archive/model";
import { closeLeanHref, leanHref, leanLocation, trailHref } from "./route";
import { tokenize, tokenLines, type TokenLine } from "./tokenize";
import "./lean.css";

interface SourceIndex {
  revision: string;
  declarations: Record<string, string>;
  aliases: Record<string, string>;
}
interface LineNote {
  id: string;
  title: string;
  text: string;
  paper: string;
  lines: [number, number];
}
interface Tie {
  id: string;
  section: string;
  expansion?: string;
  quote: string;
  note: string;
  verdict: string;
  lines: [number, number];
}
interface Original {
  id: string;
  anchor_id: string;
  phrase?: string;
  explanation: string;
  fidelity: string;
  role: string;
}
interface Hop {
  name: string;
  line: number;
}
interface Trail {
  id: string;
  title: string;
  passage: string;
  step: number;
  total: number;
  previous?: string;
  next?: string;
  references?: { line: number; name: string }[];
}
interface Decl {
  lines: [number, number];
  title?: string;
  summary?: string;
  notes: LineNote[];
  short: Tie[];
  original: Original[];
  uses: Hop[];
  usedBy: Hop[];
  trails: Trail[];
}
interface Ref {
  line: number;
  start: number;
  end: number;
  name: string;
}
interface Module {
  name: string;
  path: string;
  source: string;
  declarations: Record<string, Decl>;
  references: Ref[];
}

function subscribe(fn: () => void) {
  window.addEventListener("hashchange", fn);
  return () => window.removeEventListener("hashchange", fn);
}
const getHash = () => window.location.hash;

function Prose({ value }: { value: string }) {
  // Prose retains each author's labels; only recorded cross-references become links.
  return (
    <>
      {value.split(/(\[[^\]\n]*\]\(#[^)]+\)|`[^`]+`)/gu).map((part, i) => {
        const link = part.match(/^\[([^\]]*)\]\(#(lean|mark|ref):(.+)\)$/u);
        if (link) {
          const dest =
            link[2] === "lean"
              ? leanHref(link[3])
              : link[2] === "mark"
                ? address("notes", link[3])
                : "https://math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/rh-outline.pdf#nameddest=cite." +
                  encodeURIComponent(link[3]);
          return (
            <a key={i} href={dest}>
              <MathSnippet value={link[1]} />
            </a>
          );
        }
        return part.startsWith("`") ? (
          <code key={i}>{part.slice(1, -1)}</code>
        ) : (
          <MathSnippet key={i} value={part} />
        );
      })}
    </>
  );
}

function ShortLink({ row }: { row: Tie }) {
  return (
    <a
      href={href({
        section: row.section,
        expansion: row.expansion,
        owner: row.expansion,
        record: row.id,
      })}
    >
      <MathSnippet value={row.quote} />
    </a>
  );
}

function LeanCode({
  line,
  refs,
  indent,
}: {
  line: TokenLine;
  refs: Ref[];
  indent: string;
}) {
  let column = line.indent;
  return (
    <code>
      {indent}
      {line.pieces.map(({ token, text }, i) => {
        const start = column,
          end = start + text.length;
        column = end;
        const cuts = new Set([start, end]);
        for (const ref of refs)
          if (ref.start < end && ref.end > start) {
            cuts.add(Math.max(start, ref.start));
            cuts.add(Math.min(end, ref.end));
          }
        const points = [...cuts].sort((a, b) => a - b);
        return (
          <span key={i} className={"lean-t lean-t--" + token.kind}>
            {points.slice(0, -1).map((pos, j) => {
              const end = points[j + 1],
                ref = refs.find((r) => r.start <= pos && end <= r.end);
              const piece = text.slice(pos - start, end - start);
              return ref ? (
                <a href={leanHref(ref.name)} key={j} title={"Open " + ref.name}>
                  {piece}
                </a>
              ) : (
                <Fragment key={j}>{piece}</Fragment>
              );
            })}
          </span>
        );
      })}
    </code>
  );
}

function ReadingNote({ note }: { note: LineNote }) {
  return (
    <aside className="lean-view__note" data-lean-note={note.id}>
      <div className="lean-view__eyebrow">
        Reading note ·{" "}
        {note.lines[0] === note.lines[1]
          ? "line " + note.lines[0]
          : "lines " + note.lines.join("–")}
      </div>
      <strong>{note.title}</strong>
      <p>
        <Prose value={note.text} />
      </p>
      <a href={address("notes", note.paper)}>Passage in the original outline</a>
    </aside>
  );
}

function SourceBody({
  name,
  mod,
  revision,
  focus,
}: {
  name: string;
  mod: Module;
  revision: string;
  focus?: number;
}) {
  const decl = mod.declarations[name];
  const sourceLines = useMemo(
    () => mod.source.replace(/\n$/, "").split("\n"),
    [mod],
  );
  const syntax = useMemo(() => tokenLines(tokenize(mod.source)), [mod]);
  const max = sourceLines.length;
  const focused = focus && focus <= max ? focus : decl.lines[0];
  const [all, setAll] = useState(false);
  const [input, setInput] = useState("");
  const [invalid, setInvalid] = useState(false);
  const allNotes = Object.values(mod.declarations).flatMap((d) => d.notes);
  const start = all
    ? 1
    : Math.max(
        1,
        Math.min(focused, decl.lines[0], ...decl.notes.map((n) => n.lines[0])) -
          2,
      );
  const stop = all
    ? max
    : Math.min(
        max,
        Math.max(focused, decl.lines[1], ...decl.notes.map((n) => n.lines[1])) +
          2,
      );
  const annotations = allNotes.filter(
    (n) => n.lines[0] >= start && n.lines[0] <= stop,
  );
  const upstream =
    "https://github.com/lsernau/grh-lean/blob/" +
    revision +
    "/grh/src/" +
    mod.path +
    "#L" +
    focused;
  const shortAt = new Map<number, Tie[]>();
  for (const row of decl.short) {
    const at = row.lines[0];
    shortAt.set(at, [...(shortAt.get(at) ?? []), row]);
  }
  function go(e: React.FormEvent) {
    e.preventDefault();
    const target = Number(input);
    if (!Number.isSafeInteger(target) || target < 1 || target > max) {
      setInvalid(true);
      return;
    }
    setInvalid(false);
    window.location.hash = leanHref(name, target);
    setInput("");
  }
  useEffect(() => {
    if (!focus) return;
    const timer = requestAnimationFrame(() => {
      const line = document.querySelector<HTMLElement>(
        `.lean-view [data-lean-line="${focused}"]`,
      );
      if (
        line &&
        !line
          .closest(".modal__body")
          ?.querySelector<HTMLElement>(".lean-view__source")
          ?.contains(document.activeElement)
      ) {
        const marker = line.parentElement?.querySelector<HTMLElement>(
          ".lean-view__note, .lean-view__declaration-note",
        );
        (marker ?? line).scrollIntoView({
          block: "nearest",
          behavior: "instant",
        });
      }
    });
    return () => cancelAnimationFrame(timer);
  }, [focus, focused]);
  return (
    <>
      <header className="lean-view__declaration">
        <div className="lean-view__eyebrow">Lean source</div>
        <h3>{decl.title || name.split(".").at(-1)}</h3>
        <code>{name}</code>
        <p>
          <a href={upstream} target="_blank" rel="noreferrer">
            {mod.path} · {revision.slice(0, 8)} ↗
          </a>
        </p>
      </header>
      <div className="lean-view__toolbar">
        <button type="button" onClick={() => setAll(!all)}>
          {all ? "Show declaration" : "Show whole file"}
        </button>
        <form onSubmit={go}>
          <label>
            Go to line{" "}
            <input
              inputMode="numeric"
              value={input}
              placeholder={String(focused)}
              aria-invalid={invalid}
              onChange={(e) => {
                setInput(e.target.value);
                setInvalid(false);
              }}
            />
          </label>
          <button type="submit">Go</button>
        </form>
        {invalid && <span role="status">Enter a line from 1 to {max}.</span>}
      </div>
      <section
        className="lean-view__source"
        aria-label="Annotated source lines"
      >
        {sourceLines.slice(start - 1, stop).map((text, i) => {
          const n = i + start,
            ties = shortAt.get(n);
          return (
            <div key={n}>
              {n === decl.lines[0] && decl.summary && (
                <aside className="lean-view__declaration-note">
                  <span className="lean-view__eyebrow">
                    Declaration summary
                  </span>
                  <p>
                    <Prose value={decl.summary} />
                  </p>
                </aside>
              )}
              {annotations
                .filter((note) => note.lines[0] === n)
                .map((note) => (
                  <ReadingNote key={note.id} note={note} />
                ))}
              {ties && (
                <details className="lean-view__line-ties">
                  <summary>
                    {ties.length === 1
                      ? "One short-edition tie"
                      : ties.length + " short-edition ties"}
                  </summary>
                  {ties.map((t) => (
                    <div key={t.id}>
                      <strong>{t.verdict}</strong> · <ShortLink row={t} />
                      <p>
                        <Prose value={t.note} />
                      </p>
                    </div>
                  ))}
                </details>
              )}
              <div
                className={
                  "lean-view__line" + (n === focused ? " is-active" : "")
                }
                data-lean-line={n}
              >
                <a
                  className="lean-view__line-number"
                  href={leanHref(name, n)}
                  aria-label={"Line " + n}
                  aria-current={n === focused ? "location" : undefined}
                >
                  {n}
                </a>
                <LeanCode
                  line={syntax[n - 1]}
                  refs={mod.references.filter((r) => r.line === n)}
                  indent={text.match(/^\s*/)?.[0] ?? ""}
                />
              </div>
            </div>
          );
        })}
      </section>
      {decl.trails.length > 0 && (
        <section className="lean-view__connections">
          <details
            open={
              decl.trails.some(
                (trail) =>
                  trail.id ===
                  new URLSearchParams(location.hash.split("?")[1]).get(
                    "leanTrail",
                  ),
              ) || undefined
            }
          >
            <summary>Proof trails ({decl.trails.length})</summary>
            {decl.trails.map((trail) => (
              <div
                key={trail.id}
                data-lean-trail={trail.id}
                className="lean-view__trail"
              >
                <h4>{trail.title}</h4>
                <p>
                  Step {trail.step} of {trail.total} ·{" "}
                  <a href={address("notes", trail.passage)}>
                    Original manuscript passage
                  </a>
                </p>
                {trail.references?.map((ref) => (
                  <p key={ref.line}>
                    At{" "}
                    <a href={trailHref(name, trail.id, ref.line)}>
                      line {ref.line}
                    </a>{" "}
                    the proof calls <code>{ref.name}</code>.
                  </p>
                ))}
                <nav aria-label={trail.title}>
                  {trail.previous && (
                    <a href={trailHref(trail.previous, trail.id)}>
                      ← Previous step
                    </a>
                  )}
                  {trail.next && (
                    <a href={trailHref(trail.next, trail.id)}>Next step →</a>
                  )}
                </nav>
              </div>
            ))}
          </details>
        </section>
      )}
      {(decl.uses.length > 0 || decl.usedBy.length > 0) && (
        <section className="lean-view__connections">
          <h4>Source connections</h4>
          {(["uses", "usedBy"] as const).map(
            (k) =>
              decl[k].length > 0 && (
                <div key={k}>
                  <strong>{k === "uses" ? "Uses" : "Used by"}</strong>
                  <ul>
                    {decl[k].map((hop, i) => (
                      <li key={i}>
                        <a
                          href={leanHref(
                            hop.name,
                            k === "usedBy" ? hop.line : undefined,
                          )}
                        >
                          {hop.name}
                        </a>
                        {k === "uses" && (
                          <>
                            {" "}
                            ·{" "}
                            <a href={leanHref(name, hop.line)}>
                              line {hop.line}
                            </a>
                          </>
                        )}
                      </li>
                    ))}
                  </ul>
                </div>
              ),
          )}
        </section>
      )}
      {(decl.original.length > 0 || decl.short.length > 0) && (
        <section className="lean-view__connections">
          <h4>Passages linked here</h4>
          {decl.short.length > 0 && (
            <details>
              <summary>Short edition ({decl.short.length})</summary>
              <ul>
                {decl.short.map((t) => (
                  <li key={t.id}>
                    <ShortLink row={t} /> · {t.verdict}
                  </li>
                ))}
              </ul>
            </details>
          )}
          {decl.original.length > 0 && (
            <details>
              <summary>Original outline ({decl.original.length})</summary>
              <ul>
                {decl.original.map((t) => (
                  <li key={t.id}>
                    <a href={address("notes", t.anchor_id)}>
                      <MathSnippet
                        value={t.phrase ?? "Open original passage"}
                      />
                    </a>{" "}
                    · {t.fidelity}
                    <p>
                      <Prose value={t.explanation} />
                    </p>
                  </li>
                ))}
              </ul>
            </details>
          )}
        </section>
      )}
    </>
  );
}

export default function LeanSourceLayer() {
  const hash = useSyncExternalStore(subscribe, getHash);
  const { name: input, line } = leanLocation(hash);
  const index = useFile<SourceIndex>(
    input ? "./data/lean/index.json" : undefined,
  );
  const names = index?.value;
  const name =
    input && (names?.declarations[input] ? input : names?.aliases[input]);
  const module = name && names?.declarations[name];
  const data = useFile<Module>(
    module
      ? "./data/lean/modules/" + encodeURIComponent(module) + ".json"
      : undefined,
  );
  const close = useCallback(() => {
    window.location.replace(closeLeanHref(window.location.hash));
  }, []);
  if (!input) return null;
  return (
    <Modal
      title="Annotated Lean"
      placement="centre"
      className="lean-view"
      onClose={close}
    >
      {data?.value && name && names ? (
        <SourceBody
          key={name}
          name={name}
          focus={line}
          mod={data.value}
          revision={names.revision}
        />
      ) : (
        <p role="status">
          {data?.error ||
            index?.error ||
            (names && !name
              ? "This declaration is outside the reader’s Lean index."
              : "Opening the pinned source…")}
        </p>
      )}
    </Modal>
  );
}
