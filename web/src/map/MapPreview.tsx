import type { ReactNode } from "react";
import { useFile } from "../api";
import type { MapInsetProps, MapMatch } from "../MapInset";
import { useMap } from "./model";
import { Neighborhood } from "./Neighborhood";

function PassageDiagram({ match, fallback }: { match: MapMatch; fallback: ReactNode }) {
  const { map } = useMap(match.kind);
  if (!map || !(map.entering.has(match.id) || map.leaving.has(match.id)))
    return fallback;
  const context =
    match.via === "evidence-edge"
      ? "Connected through the same Lean declaration"
      : match.basis === "section"
        ? "Section map"
        : match.basis === "surrounding"
          ? "Surrounding argument"
          : match.kind === "evidence"
            ? "Evidence connections"
            : match.kind === "proof"
              ? "Proof dependencies"
              : "Argument graph";
  return (
    <section
      className="m-preview"
      aria-label="Passage map"
      data-map-basis={match.basis}
      data-map-via={match.via}
      data-map-kind={match.kind}
    >
      <h3 className="small-heading">{context}</h3>
      <Neighborhood
        key={match.kind + match.id}
        map={map}
        id={match.id}
        compact
      />
    </section>
  );
}
export default function MapPreview({
  owner,
  anchor,
  record,
  maps,
  fallback,
}: MapInsetProps & { fallback: ReactNode }) {
  const context = useFile<{ anchors: Record<string, { maps: MapMatch[] }> }>(
    !maps && anchor && owner
      ? "./data/context/" + encodeURIComponent(owner) + ".json"
      : undefined,
  );
  const entries =
    maps || (anchor && context?.value?.anchors[anchor]?.maps) || [];
  const matched = entries.filter(
    (e) => !record || !e.records?.length || e.records.includes(record),
  );
  const grade = (item: MapMatch) =>
    ({ exact: 0, surrounding: 10, section: 20 })[item.basis] +
    (item.via === "evidence-edge" ? 5 : 0) +
    (item.via === "selected-tie"
      ? -1
      : item.kind === "argument"
        ? 0
        : item.kind === "proof"
          ? 1
          : 2);
  const picked = [...matched].sort((a, b) => grade(a) - grade(b))[0];
  return picked ? <PassageDiagram key={picked.kind + picked.id} match={picked} fallback={fallback} /> : fallback;
}
