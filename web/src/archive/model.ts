export type Collection = "notes" | "comparisons" | "argument";
export type Catalog = Record<string, { title: string; url: string }>;
export type Citation = { kind: string; locator: string; page?: number };
export type Note = {
  anchor_id: string;
  note: string;
  questions?: {
    id: string;
    question: string;
    answer: string;
    evidence?: Citation[];
  }[];
  lean_ids?: string[];
  connects?: { anchor_id: string; how: string }[];
  evidence?: Citation[];
};
export type Result = {
  result_id: string;
  anchor_id: string;
  title: string;
  original_pdf_page: number;
  original_quote: string;
  adapted_quote: string;
  adapted_tex_lines: number[];
  wording: string;
  comparisons: {
    lean: { name: string; key: string };
    verdict: string;
    note: string;
  }[];
};
export type Stop = {
  n: number;
  anchor_id: string;
  statement: string;
  explanation: string;
  why_needed: string;
  lean: { name: string }[];
};
export type Edge = {
  relation: string;
  id: string;
  from: string;
  to: string;
  label: string;
  reads_as: string;
  why: string;
};
export type Graph = { route: Stop[]; nodes: { id: string }[]; edges: Edge[] };
export type Outline = {
  paper: { pdf: { url: string } };
  lean: { repository: string; revision: string };
  declarations: Record<string, [string, string]>;
  claim_titles: Record<string, string>;
  claims: Record<string, { pdf?: { page: number } }>;
  passages: Record<string, { title: string; pdf?: { page: number } }>;
  steps: { heading: string; page: number }[];
  appendix: {
    title: string;
    page: number;
    examples: Record<string, { title: string; page: number }>;
  };
};
export type Listing = {
  id: string;
  title: string;
  place: string;
  search: string;
};
export function address(kind: Collection, id?: string, question?: string) {
  const base = "#archive/" + kind + (id ? "/" + encodeURIComponent(id) : "");
  return kind === "notes" && id && question
    ? base + "/question/" + encodeURIComponent(question)
    : base;
}
export function routeFrom(hash: string): {
  kind: Collection;
  id?: string;
  question?: string;
} {
  const [, section, encoded, subroute, rawQuestion] = hash
    .split("?")[0]
    .split("/");
  const kind =
    section === "argument" || section === "comparisons" ? section : "notes";
  try {
    const id = encoded ? decodeURIComponent(encoded) : undefined;
    return kind === "notes" && subroute === "question" && id && rawQuestion
      ? { kind, id, question: decodeURIComponent(rawQuestion) }
      : { kind, id };
  } catch {
    return { kind, id: encoded };
  }
}
export function originalPlace(o: Outline, id: string) {
  const step = id.startsWith("step:") && o.steps[Number(id.slice(5)) - 1];
  const appendix =
    id === "appendix"
      ? o.appendix
      : o.appendix.examples[id.slice("appendix:".length)];
  const passage = o.passages[id];
  const title =
    o.claim_titles[id] ||
    passage?.title ||
    (step && step.heading) ||
    appendix?.title;
  const page =
    o.claims[id]?.pdf?.page ??
    passage?.pdf?.page ??
    (step ? step.page : appendix?.page);
  return {
    title: title || (id === "goal:rh" ? "The Riemann hypothesis" : id),
    page,
  };
}
export const labels: Record<Collection, string> = {
  notes: "Outline notes",
  comparisons: "Result comparisons",
  argument: "Argument map",
};
export const verdicts: Record<string, string> = {
  input: "Input to the argument",
  part: "Part of the statement",
  same: "Same statement",
  different: "Different statement",
  stronger: "Stronger Lean statement",
  weaker: "Weaker Lean statement",
  background: "Background",
};
