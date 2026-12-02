import { useFile, type Index } from "../api";
import { useMap, address, sectionAnchor } from "./model";
import ProofOverview from "./ProofOverview";
import { Neighborhood } from "./Neighborhood";
export default function MapPreview({
  section,
  label,
}: {
  section?: string;
  label?: string;
}) {
  const { map } = useMap("argument");
  const index = useFile<Index>("./data/reader.json");
  if (!map || !index?.value) return null;
  if ((!section || section === "front") && !label)
    return <ProofOverview map={map} />;
  const id = sectionAnchor(index.value, map, section, label);
  if (!id) return null;
  return (
    <section className="m-preview" aria-label="Argument map preview">
      <h3 className="small-heading">On the argument map</h3>
      <Neighborhood map={map} id={id} compact />
      <a href={address("argument", id)}>Explore this step →</a>
    </section>
  );
}
