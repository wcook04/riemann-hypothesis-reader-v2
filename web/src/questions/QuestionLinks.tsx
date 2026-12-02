import { lazy, Suspense, useId, useState } from "react";
import { useFile, type Index } from "../api";
import {
  address,
  contextIds,
  type Catalog,
  type Context,
  type Question,
} from "./model";
import "./questions.css";

const MathSnippet = lazy(() => import("../search/MathSnippet"));
const QuestionAnswer = lazy(() => import("./QuestionAnswer"));
const catalogPath = "./data/questions.json";

export function Wording({ text }: { text: string }) {
  return text.includes("$") ? (
    <Suspense fallback={text}>
      <MathSnippet value={text} />
    </Suspense>
  ) : (
    <>{text}</>
  );
}

type Prompt = Pick<Question, "key" | "question">;
type Prompts = { count: number; prompts: Prompt[] };

export function QuestionLinks(context: Context) {
  const sectionOnly =
    !!context.section && !context.record && !context.expansion;
  const sections = useFile<Record<string, Prompts>>(
    sectionOnly ? "./data/section-questions.json" : undefined,
  )?.value;
  const data = useFile<Catalog>(sectionOnly ? undefined : catalogPath)?.value;
  const match = data && contextIds(data, context);
  const section = context.section && sections?.[context.section];
  if (section)
    return (
      <PromptList
        key={context.section}
        entries={section}
        kind="section"
        id={context.section!}
      />
    );
  if (!data || !match) return null;
  const byId = new Map(data.questions.map((q) => [q.key, q]));
  const entries = {
    count: match.ids.length,
    prompts: match.ids
      .slice(0, match.kind === "record" ? undefined : 3)
      .map((key) => byId.get(key)!),
  };
  return (
    <PromptList
      key={match.kind + ":" + match.id}
      entries={entries}
      kind={match.kind}
      id={match.id}
    />
  );
}

function PromptList({
  entries,
  kind,
  id,
}: {
  entries: Prompts;
  kind: keyof Context;
  id: string;
}) {
  const group = useId();
  const precise = { [kind]: id };
  const label =
    kind === "record"
      ? "Questions about this passage"
      : kind === "expansion"
        ? "Questions about this expansion"
        : "Questions in this section";
  return (
    <section className="q-links" aria-label={label}>
      <h3>{label}</h3>
      <ul>
        {entries.prompts.map((prompt) => (
          <li key={prompt.key}>
            <QuestionDisclosure
              prompt={prompt}
              group={group}
              atRecord={kind === "record" ? id : undefined}
            />
          </li>
        ))}
      </ul>
      <a className="q-links__all" href={address(undefined, precise)}>
        Browse {entries.count} {entries.count === 1 ? "answer" : "answers"} →
      </a>
    </section>
  );
}

/** The Frontier essay reader's question fold, with the native grouped disclosure. */
function QuestionDisclosure({
  prompt,
  group,
  atRecord,
}: {
  prompt: Prompt | Question;
  group: string;
  atRecord?: string;
}) {
  const [open, setOpen] = useState(false);
  return (
    <details
      className="ask"
      name={group}
      onToggle={(event) => setOpen(event.currentTarget.open)}
    >
      <summary className="ask__q">
        <span className="ask__mark" aria-hidden="true" />
        <span className="ask__text">
          <Wording text={prompt.question} />
        </span>
      </summary>
      {open && (
        <div className="ask__a">
          <InlineAnswer prompt={prompt} atRecord={atRecord} />
        </div>
      )}
    </details>
  );
}

function InlineAnswer({
  prompt,
  atRecord,
}: {
  prompt: Prompt | Question;
  atRecord?: string;
}) {
  const known = "file" in prompt ? prompt : undefined;
  const catalog = useFile<Catalog>(known ? undefined : catalogPath);
  const index = useFile<Index>("./data/reader.json");
  const item =
    known ?? catalog?.value?.questions.find((q) => q.key === prompt.key);
  const pending = <p role="status">Opening the answer…</p>;
  const error = catalog?.error || index?.error;
  if (error) return <p role="status">{error}</p>;
  if (!item && catalog?.value)
    return <p role="status">This answer could not be found.</p>;
  if (!item || !index?.value) return pending;
  return (
    <Suspense fallback={pending}>
      <QuestionAnswer item={item} index={index.value} atRecord={atRecord} />
    </Suspense>
  );
}
