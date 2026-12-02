import type { Index } from "../api";
import type { Route } from "../navigation";
import { guideHref } from "./model";

export default function PrimerLink({
  index,
  route,
  label,
}: {
  index: Index;
  route: Route;
  label?: string;
}) {
  const owner = route.expansion ?? route.section;
  const candidates = (index.primerLinks ?? []).filter((primer) =>
    primer.needed_at.some((anchor) => {
      if (label) return anchor === label;
      return index.labels[anchor]?.id === owner;
    }),
  );
  // The guide lists every relevant primer. The margin singles one out only
  // when the selected label or document identifies a unique match.
  const primer = candidates.length === 1 ? candidates[0] : undefined;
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
