import {
  useCallback,
  useEffect,
  useMemo,
  useState,
  useSyncExternalStore,
} from "react";
import { Modal } from "../Modal";
import MathSnippet from "../search/MathSnippet";
import { href } from "../navigation";
import { address } from "../archive/model";
import { closeLeanHref, leanHref, leanLocation, trailHref } from "./route";
import { tokenize, tokenLines } from "./tokenize";
import {
  LeanCode,
  Prose,
  ReadingNote,
  useLeanSource,
  type Module,
  type Tie,
} from "./sourceParts";
import "./lean.css";

function subscribe(fn: () => void) {
  window.addEventListener("hashchange", fn);
  return () => window.removeEventListener("hashchange", fn);
}
const getHash = () => window.location.hash;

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
  const [expanded, setExpanded] = useState(false);
  const fullSpan = decl.declarationLines ?? decl.lines;
  const hasLongerDeclaration =
    fullSpan[0] < decl.lines[0] || fullSpan[1] > decl.lines[1];
  const span = expanded ? fullSpan : decl.lines;
  const [input, setInput] = useState("");
  const [invalid, setInvalid] = useState(false);
  const allNotes = Object.values(mod.declarations).flatMap((d) => d.notes);
  const start = all
    ? 1
    : Math.max(
        1,
        Math.min(focused, span[0], ...decl.notes.map((n) => n.lines[0])) - 2,
      );
  const stop = all
    ? max
    : Math.min(
        max,
        Math.max(focused, span[1], ...decl.notes.map((n) => n.lines[1])) + 2,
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
        {!all && hasLongerDeclaration && (
          <button type="button" onClick={() => setExpanded(!expanded)}>
            {expanded ? "Show cited excerpt" : "Show full declaration"}
          </button>
        )}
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
  const { name, mod, revision, error } = useLeanSource(input);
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
      {mod && name && revision ? (
        <SourceBody
          key={name}
          name={name}
          focus={line}
          mod={mod}
          revision={revision}
        />
      ) : (
        <p role="status">{error || "Opening the pinned source…"}</p>
      )}
    </Modal>
  );
}
