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

export function QuestionLinks(context: Context) {
  const data = useFile<Catalog>("./data/questions.json")?.value;
  if (!data) return null;
  const match = contextIds(data, context);
  if (!match) return null;
  const byId = new Map(data.questions.map((q) => [q.key, q]));
  const precise = { [match.kind]: match.id };
  const label =
    match.kind === "record"
      ? "Questions about this passage"
      : match.kind === "expansion"
        ? "Questions about this expansion"
        : "Questions in this section";
  return (
    <section className="q-links" aria-label={label}>
      <h3>{label}</h3>
      <ul>
        {match.ids.slice(0, 3).map((id) => (
          <li key={id}>
            <a href={address(id, precise)}>
              <Wording text={byId.get(id)!.question} />
            </a>
          </li>
        ))}
      </ul>
      <a className="q-links__all" href={address(undefined, precise)}>
        Browse {match.ids.length}{" "}
        {match.ids.length === 1 ? "answer" : "answers"} →
      </a>
    </section>
  );
}
