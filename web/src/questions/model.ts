import type { TopicData } from "../topics/useTopics";
import { topicFor } from "../topics/useTopics";

export type Question = {
  key: string;
  edition: "short" | "outline";
  owner: string;
  place: string;
  question: string;
  category: string;
  file: string;
};
export type Context = { section?: string; expansion?: string; record?: string };
export type Catalog = {
  questions: Question[];
  by: Record<keyof Context, Record<string, string[]>>;
};
export type Answer = {
  key: string;
  source: string;
  answer?: string;
  answerHtml?: string;
  question?: string;
  questionHtml?: string;
  page?: number;
  evidence?: { kind: string; locator: string }[];
  depth?: string;
};
export function contextIds(data: Catalog, context: Context) {
  for (const k of ["record", "expansion", "section"] as const) {
    const id = context[k];
    if (id && data.by[k][id]?.length)
      return { ids: data.by[k][id], kind: k, id };
  }
}
export function address(key?: string, context: Context = {}) {
  const params = new URLSearchParams();
  for (const k of ["record", "expansion", "section"] as const)
    if (context[k]) params.set(k, context[k]!);
  return (
    "#questions" +
    (key ? "/" + encodeURIComponent(key) : "") +
    (params.size ? "?" + params : "")
  );
}
export function parse(hash: string) {
  const [path, query] = hash.split("?");
  const params = new URLSearchParams(query);
  let key = "";
  try {
    key = decodeURIComponent(path.slice("#questions/".length));
  } catch {
    /* malformed addresses show the index */
  }
  const context: Context = {};
  for (const k of ["section", "expansion", "record"] as const) {
    const value = params.get(k);
    if (value) context[k] = value;
  }
  return { key, context };
}
export function topic(data: TopicData | undefined, q: Question) {
  return topicFor(data, q.edition === "short" ? "record" : "anchor", q.owner);
}
export const kinds: Record<string, string> = {
  local_derivation: "Derivation",
  worked_example: "Worked example",
  correspondence: "Comparison",
  definition: "Definition",
  scope: "Scope",
  dependency: "Dependency",
};
