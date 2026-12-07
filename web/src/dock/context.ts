import type { Evidence } from "../api";
import type { MapMatch } from "../MapInset";

export type Basis = "exact" | "surrounding" | "section";
export type Association = { basis: Basis; via: string; records?: string[] };
export type Entry = Association & {
  id: string;
  title?: string;
  kind?: string;
  path?: string;
  lines?: number[];
  owner?: string;
  page?: number;
  url?: string;
  status?: string;
};
export type LeanMatch = Association & {
  name: string;
  title?: string;
  summary?: string;
  lines: number[];
  path?: string;
  role: "primary" | "secondary";
  source?: "short" | "outline";
  record?: string;
  verdict?: string;
};
export type PassageContext = {
  notes: Entry[];
  lean: LeanMatch[];
  maps: MapMatch[];
  original: Entry[];
  expansions: Entry[];
  sources: Entry[];
};
export type ContextPage = {
  owner: string;
  section: string;
  anchors: Record<string, PassageContext>;
};

export const basisLabel: Record<Basis, string> = {
  exact: "At these words",
  surrounding: "In the surrounding passage",
  section: "Elsewhere in this section",
};

/** Same-phrase ties retain their own verdict. Mark-wide associations have no record restriction. */
export function forRecord<T extends Association>(
  items: T[] | undefined,
  id?: string,
): T[] {
  return (items ?? []).filter(
    (item) => !id || !item.records?.length || item.records.includes(id),
  );
}

export function sourceBasis(item: Association) {
  if (item.via === "evidence-edge")
    return "Connected through the same Lean declaration";
  if (item.via === "editorial-citation") return "Cited in this annotation";
  return basisLabel[item.basis];
}

export function leanChoices(
  rows: Evidence[],
  current?: Evidence,
  links?: LeanMatch[],
  selected = current?.id,
) {
  const seen = new Set<string>();
  const group = rows.flatMap((row): LeanMatch[] =>
    row.lean_name
      ? [
          {
            name: row.declaration?.qualified_name ?? row.lean_name,
            title: row.declaration?.title,
            summary: row.declaration?.summary,
            lines: row.lines ?? row.declaration?.lines ?? [],
            path: row.declaration?.path,
            role: "primary",
            record: row.id,
            basis: "exact",
            via: "formal comparison at these words",
            verdict: row.verdict,
          },
        ]
      : [],
  );
  const linked = forRecord(links, selected);
  return [
    ...linked.filter(
      (tie) => current && tie.record === current.id && tie.role === "primary",
    ),
    ...group.filter((tie) => tie.record === current?.id),
    ...linked,
    ...group,
  ].filter((item) => {
    if (seen.has(item.name)) return false;
    seen.add(item.name);
    return true;
  });
}
