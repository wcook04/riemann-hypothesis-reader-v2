import { type ReactElement, useLayoutEffect, useRef } from "react";
import { type Index, useFile } from "../api";
import { CitationLocator, Rich, type Calculations } from "../archive/Rich";
import type { Catalog as Lean, Outline } from "../archive/model";
import { fitWideMath } from "../mathFit";
import { resolveLinks } from "../navigation";
import { topicProps, useTopics } from "../topics/useTopics";
import { type Answer, type Question, topic } from "./model";

/** The standalone reader and its companion render the same answer and source links. */
export default function QuestionAnswer({
  item,
  index,
  heading,
  atRecord,
}: {
  item: Question;
  index: Index;
  heading?: ReactElement;
  atRecord?: string;
}) {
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
  const subject = heading && topic(topics, item);
  const links =
    outline?.value && declarations?.value
      ? {
          outline: outline.value,
          declarations: declarations.value,
          calculations: calculations?.value,
        }
      : undefined;
  const ready = !!answer && (!original || !!links);
  useLayoutEffect(() => {
    const scope = ref.current;
    if (!ready || !scope) return;
    resolveLinks(scope, index);
    return fitWideMath(scope);
  }, [answer, index, ready]);
  if (!ready)
    return (
      <p role="status">
        {payload?.error ||
          outline?.error ||
          declarations?.error ||
          "Opening the answer…"}
      </p>
    );
  return (
    <article
      ref={ref}
      className="q-answer"
      aria-label={heading ? "Selected answer" : undefined}
    >
      {heading && (
        <>
          <div className="q-eyebrow">
            {original ? "Author’s outline" : "Short edition"} · {item.place}
            {answer.page ? " · p. " + answer.page : ""}
          </div>
          <h2>{heading}</h2>
          {subject && (
            <p
              className="q-topic"
              {...topicProps(topics, original ? "anchor" : "record", item.owner)}
            >
              {subject.name}
            </p>
          )}
        </>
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
      {(original || atRecord !== item.owner) && (
        <p>
          <a className="q-passage" href={answer.source}>
            Read at the passage →
          </a>
        </p>
      )}
      {answer.evidence?.length && links ? (
        <details className="q-sources">
          <summary>Sources for this answer ({answer.evidence.length})</summary>
          <ul>
            {answer.evidence.map((e, i) => (
              <li key={i}>
                <strong>{e.kind}</strong>
                <div>
                  <CitationLocator text={e.locator} links={links} />
                </div>
              </li>
            ))}
          </ul>
        </details>
      ) : null}
    </article>
  );
}
