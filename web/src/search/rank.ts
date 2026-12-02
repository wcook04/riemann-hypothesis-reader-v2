export type SearchRow = {
  kind: string;
  title: string;
  context: string;
  url: string;
  text: string;
};

export const scopes = [
  "All",
  "Paper and notes",
  "Full record",
  "Maps",
  "Lean",
] as const;
export type Scope = (typeof scopes)[number];

function scopeOf(kind: string): Scope {
  if (kind === "Lean source") return "Lean";
  if (kind.endsWith("map")) return "Maps";
  if (["Outline note", "Question", "Result comparison"].includes(kind))
    return "Full record";
  return "Paper and notes";
}

// The Library search ranks words in titles ahead of words in a passage. Fold
// accents and split dotted Lean names as well as prose, so both forms work.
export function fold(text: string) {
  return (
    text
      .normalize("NFKD")
      .replace(/\p{M}/gu, "")
      .toLowerCase()
      .match(/[\p{L}\p{N}]+/gu) || []
  ).join(" ");
}

export function prepare(rows: SearchRow[]) {
  return rows.map((row) => {
    const title = fold(row.title);
    return {
      row,
      title,
      scope: scopeOf(row.kind),
      text: fold([row.context, row.text].join(" ")),
    };
  });
}

export function rank(
  index: ReturnType<typeof prepare>,
  query: string,
  scope: Scope,
) {
  const phrase = fold(query);
  if (!phrase) return [];
  const words = phrase.split(" ");
  const found: { row: SearchRow; score: number }[] = [];
  for (const entry of index) {
    if (scope !== "All" && entry.scope !== scope) continue;
    if (
      !words.every(
        (word) => entry.title.includes(word) || entry.text.includes(word),
      )
    )
      continue;
    let score =
      entry.title === phrase ? 100 : entry.title.includes(phrase) ? 60 : 0;
    if (entry.text.includes(phrase)) score += 10;
    score += words.filter((word) => entry.title.includes(word)).length * 3;
    if (entry.row.kind === "Short paper" || entry.row.kind === "Expansion")
      score += 1;
    found.push({ row: entry.row, score });
  }
  return found.sort((a, b) => b.score - a.score).map((hit) => hit.row);
}

// A search hit opens an exact location. Quote the text near its match so the
// reader can distinguish similar targets before jumping there.
export function excerpt(row: SearchRow, query: string) {
  const tokens = query.toLowerCase().match(/[\p{L}\p{N}]+/gu) || [];
  const main = row.text.trim();
  const original = main.toLowerCase();
  let i = original.indexOf(query.trim().toLowerCase());
  if (i < 0)
    i = Math.min(
      ...tokens.map((t) => original.indexOf(t)).filter((x) => x >= 0),
    );
  if (!Number.isFinite(i)) i = 0;
  let start = Math.max(0, i - 45);
  if (start > 0 && main[start] !== " ")
    start = main.lastIndexOf(" ", start) + 1;
  let end = Math.min(main.length, start + 142);
  if (end < main.length) {
    const boundary = main.lastIndexOf(" ", end);
    if (boundary > start) end = boundary;
  }
  // Keep formula delimiters together when a text match falls inside mathematics.
  if ((main.slice(0, start).match(/\$/g) || []).length % 2) {
    start = main.lastIndexOf("$", start - 1);
  }
  if ((main.slice(start, end).match(/\$/g) || []).length % 2) {
    const closing = main.indexOf("$", end);
    if (closing >= 0) end = closing + 1;
  }

  return (
    (start ? "…" : "") +
    main.slice(start, end).trim() +
    (end < main.length ? "…" : "")
  );
}

/** Translate a result's existing public address to its source classification. */
export function topicAddress(row: SearchRow) {
  const [path, query] = row.url.split("?");
  const [, collection, encoded] = path.split("/");
  const id = decodeURIComponent(encoded || "");
  if (
    row.kind.endsWith("map") &&
    (collection === "proof" ||
      collection === "argument" ||
      collection === "evidence")
  )
    return [collection, id] as const;
  if (row.kind === "Lean source") return ["lean", row.title] as const;
  if (path.startsWith("#questions/")) {
    const key = decodeURIComponent(path.slice("#questions/".length));
    const owner = key.slice(key.indexOf(":") + 1, key.lastIndexOf("/"));
    return key.startsWith("short:")
      ? (["record", owner] as const)
      : (["anchor", owner] as const);
  }
  if (row.kind === "Outline note" || row.kind === "Question")
    return ["anchor", id] as const;
  if (row.kind === "Result comparison") return ["comparison", id] as const;
  const params = new URLSearchParams(query);
  const record = params.get("record");
  if (record) return ["record", record] as const;
  const expansion = params.get("expansion");
  if (expansion) return ["expansion", expansion] as const;
  return ["section", id] as const;
}
