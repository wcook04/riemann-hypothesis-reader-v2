import { useFile, type Index } from "../api";
import type { MapInsetProps, MapMatch } from "../MapInset";
import { useMap, sectionAnchor } from "./model";
import ProofOverview from "./ProofOverview";
import { Neighborhood } from "./Neighborhood";

function PassageDiagram({ match }: { match: MapMatch }) {
  const { map } = useMap(match.kind);
  if (!map?.ids.has(match.id)) return null;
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
  section,
  label,
  owner,
  anchor,
  record,
  maps,
}: MapInsetProps) {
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
  if (picked) return <PassageDiagram match={picked} />;
  if (anchor && (maps || context?.value)) return null;
  if (anchor && owner && !context?.error) return null;
  if ((!section || section === "front") && !label && !record && !anchor)
    return <OpeningMap />;
  return (
    <SectionPreview
      section={section}
      label={label}
      passage={!!record || !!anchor}
    />
  );
}
function OpeningMap() {
  const index = useFile<Index>("./data/reader.json")?.value;
  return index?.overview ? <ProofOverview index={index} /> : null;
}
function SectionPreview({
  section,
  label,
  passage,
}: {
  section?: string;
  label?: string;
  passage: boolean;
}) {
  const { map } = useMap("argument");
  const index = useFile<Index>("./data/reader.json")?.value;
  if (!map || !index) return null;
  const id =
    label && map.ids.has(label)
      ? label
      : !passage
        ? sectionAnchor(index, map, section)
        : undefined;
  if (!id) return null;
  return (
    <PassageDiagram
      match={{
        kind: "argument",
        id,
        basis: id === label ? "exact" : "section",
        via: id,
      }}
    />
  );
}
