// Adapted from Frontier Essay Reader's QuestionsPage and its source-linked answer pane.
import { useEffect, useMemo, useRef, useState } from "react";
import { type Index, useFile } from "../api";
import { Rich, type Calculations } from "../archive/Rich";
import type { Catalog as Lean, Outline } from "../archive/model";
import { resolveLinks } from "../navigation";
import { fold } from "../search/rank";
import { topicProps, useTopics } from "../topics/useTopics";
import { Wording } from "./QuestionLinks";
import {
  address,
  contextIds,
  kinds,
  parse,
  topic,
  type Answer,
  type Catalog,
  type Question,
} from "./model";

function AnswerView({ item, index }: { item: Question; index: Index }) {
  const payload = useFile<Answer>("./data/" + item.file);
  const original = item.edition === "outline";
  const outline = useFile<Outline>(
    original ? "./data/record/outline.json" : undefined,
  );
  const declarations = useFile<Lean>(
    original ? "./data/declarations.json" : undefined,
  );
  const calculations = useFile<Calculations>(
    original ? "./data/record/calculation-index.json" : undefined,
  );
  const answer = payload?.value;
  const ref = useRef<HTMLElement>(null);
  const topics = useTopics();
  const subject = topic(topics, item);
  useEffect(() => {
    if (ref.current && answer) resolveLinks(ref.current, index);
  }, [answer, index]);
  const links =
    outline?.value && declarations?.value
      ? {
          outline: outline.value,
          declarations: declarations.value,
          calculations: calculations?.value,
        }
      : undefined;
  if (!answer || (original && !links))
    return (
      <p role="status">
        {payload?.error ||
          outline?.error ||
          declarations?.error ||
          "Opening the answer…"}
      </p>
    );
  return (
    <article ref={ref} className="q-answer" aria-label="Selected answer">
      <div className="q-eyebrow">
        {original ? "Author’s outline" : "Short edition"} · {item.place}
        {answer.page ? " · p. " + answer.page : ""}
      </div>
      <h2>
        <Wording text={item.question} />
      </h2>
      {subject && (
        <p
          className="q-topic"
          {...topicProps(topics, original ? "anchor" : "record", item.owner)}
        >
          {subject.name}
        </p>
      )}
      {answer.answerHtml ? (
        <div
          className="q-copy"
          dangerouslySetInnerHTML={{ __html: answer.answerHtml }}
        />
      ) : (
        links && (
          <div className="q-copy">
            <Rich text={answer.answer ?? ""} links={links} />
          </div>
        )
      )}
      <p>
        <a className="q-passage" href={answer.source}>
          Read at the passage →
        </a>
      </p>
      {answer.evidence?.length && links ? (
        <details className="q-sources">
          <summary>Sources for this answer ({answer.evidence.length})</summary>
          <ul>
            {answer.evidence.map((e, i) => (
              <li key={i}>
                <strong>{e.kind}</strong>
                <div>
                  <Rich text={e.locator} links={links} />
                </div>
              </li>
            ))}
          </ul>
        </details>
      ) : null}
    </article>
  );
}
export default function Questions({
  index,
  onClose,
}: {
  index: Index;
  onClose: () => void;
}) {
  const [route, setRoute] = useState(() => parse(location.hash));
  const [edition, setEdition] = useState("all");
  const [query, setQuery] = useState("");
  const [limit, setLimit] = useState(36);
  const answerRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const navigate = () => {
      setRoute(parse(location.hash));
    };
    window.addEventListener("hashchange", navigate);
    return () => window.removeEventListener("hashchange", navigate);
  }, []);
  useEffect(() => {
    if (route.key && matchMedia("(max-width:760px)").matches) {
      answerRef.current?.focus({ preventScroll: true });
      window.scrollTo({ top: 0, behavior: "instant" });
    }
  }, [route.key]);
  const catalog = useFile<Catalog>("./data/questions.json");
  const searchable = useFile<Record<string, string>>(
    query.trim() ? "./data/question-search.json" : undefined,
  );
  const all = catalog?.value;
  const context = all ? contextIds(all, route.context) : undefined;
  const hasContext = Object.keys(route.context).length > 0;
  const rows = useMemo(() => {
    if (!all || (hasContext && !context)) return [];
    const allowed = context ? new Set(context.ids) : null;
    const terms = fold(query).split(" ").filter(Boolean);
    return all.questions.filter((q) => {
      if (
        (allowed && !allowed.has(q.key)) ||
        (edition !== "all" && edition !== q.edition)
      )
        return false;
      if (!terms.length) return true;
      const text = fold(
        [
          q.question,
          q.place,
          kinds[q.category] || "",
          searchable?.value?.[q.key] || "",
        ].join(" "),
      );
      return terms.every((t) => text.includes(t));
    });
  }, [all, context?.ids, hasContext, query, searchable?.value, edition]);
  const selected = all?.questions.find((q) => q.key === route.key);
  const current = route.key ? selected : rows[0];
  return (
    <main className={"q-page" + (route.key ? " q-reading" : "")}>
      <div className="q-nav">
        <button onClick={onClose}>← Back to reading</button>
        {route.key && (
          <a className="q-index-back" href={address(undefined, route.context)}>
            Question index
          </a>
        )}
      </div>
      <h1>Questions</h1>
      {all && (
        <p className="q-intro">
          {all.questions.filter((q) => q.edition === "outline").length}{" "}
          questions from the outline and{" "}
          {all.questions.filter((q) => q.edition === "short").length} from the
          short edition, answered at the passage that prompted them.
        </p>
      )}
      {!all ? (
        <p role="status">{catalog?.error || "Opening questions…"}</p>
      ) : (
        <>
          <div className="q-tools">
            <div className="q-filter" role="group" aria-label="Edition">
              {(["all", "outline", "short"] as const).map((v, i) => (
                <button
                  key={v}
                  aria-pressed={edition === v}
                  onClick={() => {
                    setEdition(v);
                    setLimit(36);
                    if (route.key)
                      location.hash = address(undefined, route.context);
                  }}
                >
                  {["Both editions", "Author’s outline", "Short edition"][i]}
                </button>
              ))}
            </div>
            <input
              type="search"
              aria-label="Search questions and answers"
              placeholder="Search questions and answers"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setLimit(36);
                if (route.key)
                  location.hash = address(undefined, route.context);
              }}
            />
          </div>
          {hasContext && (
            <p className="q-context">
              {context
                ? "Questions linked to this " +
                  (context.kind === "record" ? "passage" : context.kind) +
                  "."
                : "No question links for this passage."}{" "}
              <a href={address()}>See all questions</a>
            </p>
          )}
          <div className="q-layout">
            <section className="q-index" aria-label="Question index">
              <p className="q-count" aria-live="polite">
                {rows.length} {rows.length === 1 ? "question" : "questions"}
                {query.trim() &&
                  !searchable?.value &&
                  (searchable?.error
                    ? " · Answer search unavailable"
                    : " · Searching answers…")}
              </p>
              <ul>
                {rows.slice(0, limit).map((q) => (
                  <li key={q.key}>
                    <a
                      href={address(q.key, route.context)}
                      aria-current={current?.key === q.key ? "true" : undefined}
                    >
                      <small>
                        {q.edition === "short" ? "Short edition" : "Outline"} ·{" "}
                        {q.place}
                        {q.category
                          ? " · " + (kinds[q.category] || q.category)
                          : ""}
                      </small>
                      <Wording text={q.question} />
                    </a>
                  </li>
                ))}
              </ul>
              {rows.length > limit && (
                <button
                  className="q-more"
                  onClick={() => setLimit((n) => n + 36)}
                >
                  More questions
                </button>
              )}
            </section>
            <div ref={answerRef} className="q-detail" tabIndex={-1}>
              {current && <AnswerView item={current} index={index} />}
              {route.key && !selected && (
                <p role="status">
                  Question not found.{" "}
                  <a href={address()}>Browse all questions</a>
                </p>
              )}
            </div>
          </div>
        </>
      )}
    </main>
  );
}
