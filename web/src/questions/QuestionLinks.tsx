import { lazy, Suspense } from "react";
import { useFile } from "../api";
import { address, contextIds, type Catalog, type Context } from "./model";
import "./questions.css";

const MathSnippet = lazy(() => import("../search/MathSnippet"));
export function Wording({ text }: { text: string }) {
  return text.includes("$") ? (
    <Suspense fallback={text}>
      <MathSnippet value={text} />
    </Suspense>
  ) : (
    <>{text}</>
  );
}

type Prompts = { count: number; prompts: { key: string; question: string }[] };

export function QuestionLinks(context: Context) {
  const sectionOnly =
    !!context.section && !context.record && !context.expansion;
  const sections = useFile<Record<string, Prompts>>(
    sectionOnly ? "./data/section-questions.json" : undefined,
  )?.value;
  const data = useFile<Catalog>(
    sectionOnly ? undefined : "./data/questions.json",
  )?.value;
  const match = data && contextIds(data, context);
  const section = context.section && sections?.[context.section];
  if (section)
    return (
      <PromptList entries={section} kind="section" id={context.section!} />
    );
  if (!data || !match) return null;
  const byId = new Map(data.questions.map((q) => [q.key, q]));
  const entries = {
    count: match.ids.length,
    prompts: match.ids.slice(0, 3).map((key) => byId.get(key)!),
  };
  return <PromptList entries={entries} kind={match.kind} id={match.id} />;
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
        {entries.prompts.map(({ key, question }) => (
          <li key={key}>
            <a href={address(key, precise)}>
              <Wording text={question} />
            </a>
          </li>
        ))}
      </ul>
      <a className="q-links__all" href={address(undefined, precise)}>
        Browse {entries.count} {entries.count === 1 ? "answer" : "answers"} →
      </a>
    </section>
  );
}
