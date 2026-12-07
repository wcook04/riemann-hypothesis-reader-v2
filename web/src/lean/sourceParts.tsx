// Shared by the passage dock and full source viewer. LeanCode uses the mathematical
// readers' tokenizer; ReadingNote keeps editorial text separate from the source.
import { Fragment } from "react";
import { useFile } from "../api";
import { address } from "../archive/model";
import MathSnippet from "../search/MathSnippet";
import { leanHref } from "./route";
import { tokenize, tokenLines, type TokenLine } from "./tokenize";

interface SourceIndex {
  revision: string;
  declarations: Record<string, string>;
  aliases: Record<string, string>;
}
interface LineNote {
  id: string;
  title: string;
  text: string;
  paper?: string;
  lines: [number, number];
}
export interface Tie {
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
  declarationLines?: [number, number];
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
export interface Module {
  name: string;
  path: string;
  source: string;
  declarations: Record<string, Decl>;
  references: Ref[];
}

export function Prose({ value }: { value: string }) {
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

export function LeanCode({
  line,
  refs,
  indent,
  onWalk,
}: {
  line: TokenLine;
  refs: Ref[];
  indent: string;
  onWalk?: (name: string) => void;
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
                <a
                  href={leanHref(ref.name)}
                  key={j}
                  title={"Open " + ref.name}
                  onClick={
                    onWalk
                      ? (event) => {
                          if (
                            event.button !== 0 ||
                            event.metaKey ||
                            event.ctrlKey ||
                            event.shiftKey ||
                            event.altKey
                          )
                            return;
                          event.preventDefault();
                          onWalk(ref.name);
                        }
                      : undefined
                  }
                >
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

export function ReadingNote({ note }: { note: LineNote }) {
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
      {note.paper && <a href={address("notes", note.paper)}>Passage in the original outline</a>}
    </aside>
  );
}

type PreparedSource = {
  lines: string[];
  syntax: TokenLine[];
  linked: Map<number, Ref[]>;
};

const syntaxCache = new WeakMap<Module, PreparedSource>();
export function prepareSource(mod: Module) {
  let prepared = syntaxCache.get(mod);
  if (!prepared) {
    const linked = new Map<number, Ref[]>();
    for (const reference of mod.references) {
      const group = linked.get(reference.line);
      if (group) group.push(reference);
      else linked.set(reference.line, [reference]);
    }
    prepared = {
      lines: mod.source.replace(/\n$/, "").split("\n"),
      syntax: tokenLines(tokenize(mod.source)),
      linked,
    };
    syntaxCache.set(mod, prepared);
  }
  return prepared;
}

export function useLeanSource(input?: string | null, pinnedPath?: string) {
  const index = useFile<SourceIndex>(
    input ? "./data/lean/index.json" : undefined,
  );
  const registry = index?.value;
  const name =
    input && (registry?.declarations[input] ? input : registry?.aliases[input]);
  const module = name && registry?.declarations[name];
  const hint = pinnedPath
    ?.match(/^grh\/src\/(.+)\.lean$/)?.[1]
    .replaceAll("/", ".");
  const request = module ?? hint;
  const data = useFile<Module>(
    request
      ? "./data/lean/modules/" + encodeURIComponent(request) + ".json"
      : undefined,
  );
  return {
    name,
    mod: module === data?.value?.name ? data?.value : undefined,
    revision: registry?.revision,
    error:
      data?.error ||
      index?.error ||
      (input && registry && !name
        ? "This declaration is outside the reader’s Lean index."
        : undefined),
  };
}
