// Adapted from the Frontier Essay Reader command palette. Its native dialog,
// arrow-key navigation and matched excerpts now resolve to named evidence and editions.
import {
  lazy,
  Suspense,
  useId,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { useFile } from "../api";
import { leanHref } from "../lean/route";
import { topicFor, topicProps, useTopics } from "../topics/useTopics";
import {
  excerpt,
  prepare,
  rank,
  scopes,
  topicAddress,
  type Scope,
  type SearchRow,
} from "./rank";
import "./search.css";

const MathSnippet = lazy(() => import("./MathSnippet"));
function snippet(value: string) {
  return value.includes("$") ? (
    <Suspense fallback={value}>
      <MathSnippet value={value} />
    </Suspense>
  ) : (
    value
  );
}

type Props = {
  opener: HTMLElement | null;
  readingHash: string;
  onClose: () => void;
  onChoose: (hash: string) => void;
};

export default function Search({ opener, readingHash, onClose, onChoose }: Props) {
  const topics = useTopics();
  const dialog = useRef<HTMLDialogElement>(null);
  const field = useRef<HTMLInputElement>(null);
  const uid = useId();
  const [query, setQuery] = useState("");
  const [scope, setScope] = useState<Scope>("All");
  const [active, setActive] = useState(0);
  const [limit, setLimit] = useState(18);
  const file = useFile<SearchRow[]>("./data/search.json");
  const searchable = useMemo(() => prepare(file?.value ?? []), [file?.value]);
  const hits = useMemo(
    () => rank(searchable, query, scope),
    [searchable, query, scope],
  );
  const shown = hits.slice(0, limit);

  useLayoutEffect(() => {
    const host = dialog.current;
    host?.showModal();
    field.current?.focus({ preventScroll: true });
    return () => {
      host?.close();
      if (opener?.isConnected) opener.focus({ preventScroll: true });
    };
  }, [opener]);
  const choose = (url: string) => {
    onClose();
    const target = new URLSearchParams(url.split("?")[1]);
    const declaration = target.get("lean");
    onChoose(declaration
      ? leanHref(declaration, Number(target.get("leanLine")), readingHash)
      : url);
  };
  const change = (value: string) => {
    setQuery(value);
    setLimit(18);
    setActive(0);
  };
  const move = (step: number) => {
    const target = Math.min(shown.length - 1, Math.max(0, active + step));
    if (target < 0) return;
    setActive(target);
    document
      .getElementById(uid + "-" + target)
      ?.scrollIntoView({ block: "nearest" });
  };

  return (
    <dialog
      ref={dialog}
      className="rhv-search"
      aria-label="Search the reader"
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
      onKeyDown={(event) => {
        if (event.key === "Escape") {
          event.preventDefault();
          event.stopPropagation();
          onClose();
          return;
        }
        if (event.key !== "Tab") return;
        const first = field.current;
        const buttons = event.currentTarget.querySelectorAll<HTMLButtonElement>(
          "button:not([tabindex='-1'])",
        );
        const last = buttons.item(buttons.length - 1);
        if (event.shiftKey && event.target === first && last) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && event.target === last && first) {
          event.preventDefault();
          first.focus();
        }
      }}
      onClick={(event) => {
        if (event.target === dialog.current) onClose();
      }}
    >
      <div className="rhv-search__body">
        <div className="rhv-search__head">
          <input
            ref={field}
            className="rhv-search__field"
            type="search"
            role="combobox"
            aria-autocomplete="list"
            aria-expanded={Boolean(shown.length)}
            aria-controls={uid + "-results"}
            aria-activedescendant={
              shown[active] ? uid + "-" + active : undefined
            }
            aria-label="Search the paper, notes and maps"
            placeholder="Search a phrase, theorem or Lean name"
            value={query}
            onChange={(e) => change(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "ArrowDown") move(1);
              else if (e.key === "ArrowUp") move(-1);
              else if (e.key === "Enter" && shown[active])
                choose(shown[active].url);
              else return;
              e.preventDefault();
            }}
          />
          <button
            className="rhv-search__close"
            onClick={onClose}
            aria-label="Close search"
          >
            ×
          </button>
        </div>
        <div
          className="rhv-search__scopes"
          role="group"
          aria-label="Search within"
        >
          {scopes.map((s) => (
            <button
              key={s}
              aria-pressed={scope === s}
              onClick={() => {
                setScope(s);
                setActive(0);
                setLimit(18);
                field.current?.focus();
              }}
            >
              {s}
            </button>
          ))}
        </div>
        <p className="rhv-search__note" role="status" aria-live="polite">
          {file?.error
            ? "The search index could not be loaded."
            : !file?.value
              ? "Loading the search index…"
              : !query.trim()
                ? "Search the paper and expansions, the original questions, the formal sources, and the maps."
                : hits.length
                  ? hits.length.toLocaleString() +
                    (hits.length === 1 ? " result" : " results")
                  : "No matches for these words."}
        </p>
        <ul
          id={uid + "-results"}
          role="listbox"
          aria-label="Search results"
          className="rhv-search__list"
        >
          {shown.map((hit, i) => {
            const [group, id] = topicAddress(hit);
            const topic = topicFor(topics, group, id);
            return (
              <li key={hit.url + hit.title} role="presentation">
                <button
                  id={uid + "-" + i}
                  className="rhv-search__hit"
                  role="option"
                  aria-selected={i === active}
                  tabIndex={-1}
                  onMouseEnter={() => setActive(i)}
                  onClick={() => choose(hit.url)}
                >
                  <span className="rhv-search__where">
                    {hit.kind}
                    {hit.context && " · " + hit.context}
                    {topic && (
                      <span
                        className="rhv-search__topic"
                        {...topicProps(topics, group, id)}
                      >
                        {topic.name}
                      </span>
                    )}
                  </span>
                  <strong>{snippet(hit.title)}</strong>
                  {hit.text && !hit.kind.endsWith("map") && (
                    <span className="rhv-search__found">
                      {snippet(excerpt(hit, query))}
                    </span>
                  )}
                </button>
              </li>
            );
          })}
        </ul>
        {hits.length > limit && (
          <button
            className="rhv-search__more"
            onClick={() => setLimit((n) => n + 30)}
          >
            More results
          </button>
        )}
      </div>
    </dialog>
  );
}
