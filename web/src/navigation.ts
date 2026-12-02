import type { Index, Location } from "./api";

export type Route = {
  section: string;
  format?: string;
  pane?: string;
  expansion?: string;
  anchor?: string;
  record?: string;
  label?: string;
  panel?: string;
  term?: string;
  owner?: string;
};
export const front: Route = { section: "front" };

export function readRoute(hash: string): Route {
  const [path, query] = hash.replace(/^#\/?/, "").split("?");
  const args = new URLSearchParams(query);
  let section = "front";
  try {
    if (path?.startsWith("read/")) section = decodeURIComponent(path.slice(5));
  } catch {
    section = "unknown";
  }
  const next: Route = { section };
  for (const key of [
    "format",
    "pane",
    "expansion",
    "owner",
    "anchor",
    "record",
    "label",
    "panel",
    "term",
  ] as const) {
    const value = args.get(key);
    if (value) next[key] = value;
  }
  return next;
}
export function href(route: Route) {
  const query = new URLSearchParams();
  for (const [k, v] of Object.entries(route))
    if (k !== "section" && v) query.set(k, v);
  return (
    "#/read/" +
    encodeURIComponent(route.section) +
    (query.size ? "?" + query : "")
  );
}
export function locate(
  index: Index,
  loc: Location,
  extra: Partial<Route> = {},
): Route | undefined {
  if (loc.kind === "section") return { section: loc.id, ...extra };
  const exp = index.expansions.find((e) => e.id === loc.id);
  return exp
    ? { section: exp.section, expansion: exp.id, owner: exp.id, ...extra }
    : undefined;
}
export function pdfPage(url: string, page?: number | string) {
  const n = String(page ?? "").match(/\d+/)?.[0];
  return n ? url.split("#")[0] + "#page=" + n : url;
}

export function resolveLinks(root: Element, index: Index) {
  for (const node of root.querySelectorAll<HTMLAnchorElement>(
    "a[data-target-kind][data-target-id]",
  )) {
    const kind = node.dataset.targetKind;
    if (kind !== "section" && kind !== "expansion") continue;
    const next = locate(
      index,
      { kind, id: node.dataset.targetId! },
      { label: node.dataset.label },
    );
    if (next) node.href = href(next);
  }
}
