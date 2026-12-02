import { useEffect, useMemo, useState } from "react";
import { useFile, type Index } from "../api";
import type { Outline, Catalog } from "../archive/model";

export const maps = {
  argument: {
    title: "Argument",
    source: "argument-graph",
    start: "thm:criterion",
    description:
      "Follow the steps in the outline, including which results prove or bound the next step.",
  },
  proof: {
    title: "Proof map",
    source: "proof-map",
    start: "thm:criterion",
    description:
      "Trace transfers between passages. The main transfers are distinguished from examples, context and other connections.",
  },
  evidence: {
    title: "Evidence",
    source: "evidence-graph",
    start: "anchor:thm:criterion",
    description:
      "Compare the outline with Lean declarations and supporting sources. These judgments preserve the earlier full-edition review.",
  },
} as const;

export type Kind = keyof typeof maps;
export const kinds = Object.keys(maps) as Kind[];
export type Edge = {
  id: string;
  from: string;
  to: string;
  relation?: string;
  kind?: string;
  label?: string;
  reads_as?: string;
  why?: string;
  how?: string;
  note?: string;
  main?: boolean;
  basis?: string;
  stated_in?: number[][];
  fidelity?: string;
  evidence?: { kind: string; locator: string; page?: number }[];
};
type RawNode = { id: string; title?: string };
type Stop = {
  anchor_id: string;
  statement: string;
  why_needed: string;
  n: number;
};
export type RawGraph = { nodes?: RawNode[]; edges: Edge[]; route?: Stop[] };
export type Marks = {
  read_order: string[];
  pdf_marks: { marks: Record<string, { boxes: number[][] }> };
  bibliography: Record<string, { page: number; destination: string }>;
};
export function address(kind: Kind, id?: string) {
  return "#map/" + kind + (id ? "/" + encodeURIComponent(id) : "");
}
function readRoute() {
  const [, raw, encoded] = window.location.hash.split("?")[0].split("/");
  const kind: Kind = raw === "proof" || raw === "evidence" ? raw : "argument";
  try {
    return {
      kind,
      id: encoded ? decodeURIComponent(encoded) : maps[kind].start,
    };
  } catch {
    return { kind, id: encoded };
  }
}
export function useRoute() {
  const [route, setRoute] = useState(readRoute);
  useEffect(() => {
    const sync = () => setRoute(readRoute());
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, []);
  return route;
}
export function useMap(kind: Kind) {
  const raw = useFile<RawGraph>("./data/record/" + maps[kind].source + ".json");
  const proof = useFile<RawGraph>("./data/record/proof-map.json");
  const outline = useFile<Outline>(
    kind === "evidence" ? "./data/record/outline.json" : undefined,
  );
  const decls = useFile<Catalog>(
    kind === "evidence" ? "./data/declarations.json" : undefined,
  );
  const error = raw?.error || proof?.error || outline?.error || decls?.error;
  const map = useMemo(() => {
    if (
      !raw?.value ||
      !proof?.value ||
      (kind === "evidence" && (!outline?.value || !decls?.value))
    )
      return;
    const titles = new Map(
      (proof.value.nodes || []).map((n) => [n.id, n.title || n.id]),
    );
    titles.set("goal:rh", "The Riemann hypothesis");
    const ids = new Set(raw.value.nodes?.map((n) => n.id));
    const entering = new Map<string, Edge[]>(),
      leaving = new Map<string, Edge[]>();
    function append(index: Map<string, Edge[]>, key: string, edge: Edge) {
      const group = index.get(key);
      if (group) group.push(edge);
      else index.set(key, [edge]);
    }
    for (const edge of raw.value.edges) {
      ids.add(edge.from);
      ids.add(edge.to);
      append(entering, edge.to, edge);
      append(leaving, edge.from, edge);
    }
    const title = (id: string) => {
      if (id.startsWith("lean:")) {
        const key = id.slice(5);
        const name = outline?.value?.declarations[key]?.[1] || key;
        return decls?.value?.[name]?.title || name;
      }
      if (id.startsWith("mathlib:")) return id.slice(8);
      if (id.startsWith("ref:")) return "Reference · " + id.slice(4);
      const key = anchorId(id);
      return titles.get(key) || key;
    };
    return { kind, ids, entering, leaving, title, raw: raw.value };
  }, [raw?.value, proof?.value, outline?.value, decls?.value, kind]);
  return { map, error };
}
export type MapData = NonNullable<ReturnType<typeof useMap>["map"]>;
export const anchorId = (id: string) =>
  id.startsWith("anchor:") ? id.slice(7) : id;
export const relation = (edge: Edge) =>
  (edge.relation || edge.kind || "connection").replaceAll("_", " ");
export function sectionAnchor(
  index: Index,
  map: MapData,
  section?: string,
  label?: string,
) {
  if (label && map.ids.has(label)) return label;
  if (!section || section === "front")
    return map.ids.has("thm:criterion") ? "thm:criterion" : undefined;
  const candidates = Object.keys(index.labels).filter((k) => {
    const p = index.labels[k];
    return p.kind === "section" && p.id === section && map.ids.has(k);
  });
  return candidates.find((k) => /^(thm|prop|lem):/.test(k)) || candidates[0];
}
