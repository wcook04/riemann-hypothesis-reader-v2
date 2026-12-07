import { useEffect, useState } from "react";

export type Kind = "notes" | "ties" | "literature_ties";
export type Location = { kind: "section" | "expansion"; id: string };
type DocumentRef = { id: string; title: string; file: string };
export type Section = DocumentRef & {
  number: number | string | null;
  pages?: string;
  count: Record<Kind | "expansions", number>;
};
export type Expansion = DocumentRef & {
  explanationHtml?: string;
  kind: string;
  section: string;
  fullSectionPage?: number;
  fullEditionPage?: number;
  source?: { section: string; quote: string; tex_lines: number[] } | null;
  page?: number;
};
export type Overview = {
  goal: string;
  bySection?: Record<string, { node: string; exact: boolean }>;
  nodes: string[];
  edges: { from: string; to: string; via: string[] }[];
  titles: Record<string, string>;
  routes: Record<
    string,
    Location & { label?: string; anchor?: string; record?: string }
  >;
};
export type Index = {
  title: string;
  sections: Section[];
  expansions: Expansion[];
  labels: Record<string, Location & { number?: string; page?: number; pdfPage?: number }>;
  rowLocations: Record<string, Location>;
  overview: Overview;
  primerLinks: { id: string; title: string; needed_at: string[] }[];
  documents: Record<"short" | "expansions" | "full" | "outline", string> & {
    outlinePrevious?: string;
  };
};
export type Anchor = {
  records: string[];
  expansions: string[];
  quote: string;
  tex_lines?: number[];
};
export type Evidence = {
  kind: Kind;
  id: string;
  html: string;
  note: string;
  quote: string;
  questionsHtml?: { question: string; answer: string }[];
  lean_name?: string;
  verdict?: string;
  module?: string;
  lines?: number[];
  url?: string;
  ref?: string;
  declaration?: {
    name?: string;
    qualified_name?: string;
    title?: string;
    path?: string;
    lines?: number[];
    url?: string;
    statement?: string;
    summary?: string;
  };
  source_url?: string;
  sources?: { label: string; url: string }[];
  source_status?: "confirmed" | "partial" | "pending";
  source_basis?: string;
  source_locator?: string;
  reference?: string;
  referenceHtml?: string;
  relation?: string;
  location?: string;
  statement?: string;
  statementHtml?: string;
};
export type Page = {
  id: string;
  title: string;
  html: string;
  records: Record<string, Evidence>;
  anchors: Record<string, Anchor>;
  expansions: string[];
};
export const repo = "https://github.com/wcook04/riemann-hypothesis-reader-v2";
export const statusUrl = repo + "/blob/main/docs/mathematical-status.md";

const requests = new Map<string, Promise<unknown>>();
export function load<T>(path: string): Promise<T> {
  if (!requests.has(path)) {
    requests.set(
      path,
      fetch(path)
        .then((response) => {
          if (!response.ok)
            throw new Error(
              `Could not open ${path} (HTTP ${response.status}).`,
            );
          return response.json();
        })
        .catch((error) => {
          requests.delete(path);
          throw error;
        }),
    );
  }
  return requests.get(path) as Promise<T>;
}
export function useFile<T>(path?: string) {
  const [state, setState] = useState<{
    path: string;
    value?: T;
    error?: string;
  }>();
  useEffect(() => {
    if (!path) return;
    let active = true;
    load<T>(path).then(
      (value) => active && setState({ path, value }),
      (error) => active && setState({ path, error: String(error) }),
    );
    return () => {
      active = false;
    };
  }, [path]);
  return state?.path === path ? state : undefined;
}
