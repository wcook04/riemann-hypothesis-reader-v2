import { useFile, type Index } from "../api";
import type { Outline } from "../archive/model";
import type { Route } from "../navigation";
import {
  contextualPrimers,
  guideHref,
  guidesFile,
  type GuideData,
} from "./model";

export default function PrimerLink({
  index,
  route,
  label,
}: {
  index: Index;
  route: Route;
  label?: string;
}) {
  const guides = useFile<GuideData>(guidesFile)?.value;
  const outline = useFile<Outline>("./data/record/outline.json")?.value;
  if (!guides || !outline) return null;
  const primer = label
    ? guides.primer.find((p) => p.needed_at.includes(label))
    : contextualPrimers(guides.primer, index, outline, route.section)[0];
  if (!primer) return null;
  return (
    <a
      className="primer-context-link"
      href={guideHref(route, "guide", "primer:" + primer.id)}
    >
      Primer · {primer.title} →
    </a>
  );
}
