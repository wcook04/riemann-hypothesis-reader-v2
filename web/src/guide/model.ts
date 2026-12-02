import type { Index } from "../api";
import { type Outline, address, originalPlace } from "../archive/model";
import { href, locate, type Route } from "../navigation";

export type Term = {
  term: string;
  tex?: string;
  definition: string;
  convention?: string;
  differs_from_paper?: string;
  introduced_at: string;
  used_at: string[];
  lean: string[];
};
export type Primer = {
  id: string;
  title: string;
  text: string;
  for: string;
  needed_at: string[];
};
export type GuideData = {
  glossary: Term[];
  primer: Primer[];
  section_aids: { section: string; aid: string }[];
  showcase: { anchor_id: string; why: string }[];
};
export type RouteData = {
  route: {
    n: number;
    anchor_id: string;
    title: string;
    statement: string;
    explanation: string;
  }[];
};
type ContextOutline = Outline & {
  steps: (Outline["steps"][number] & { section?: string })[];
  passages: Record<string, { step?: string }>;
};
export const guidesFile = "./data/record/guides.json";

export function guideHref(
  route: Route,
  panel: "guide" | "glossary",
  term?: string,
) {
  return href({ ...route, panel, term });
}

export function passageLink(index: Index, outline: Outline, id: string) {
  const place = originalPlace(outline, id);
  const loc = index.labels[id];
  const dest = loc && locate(index, loc, { label: id });
  const title =
    place.title === id && dest
      ? index.sections.find((s) => s.id === dest.section)?.title || id
      : place.title;
  return {
    href: dest ? href(dest) : address("notes", id),
    title,
    label: dest
      ? dest.expansion
        ? "Short-edition expansion"
        : "Short edition"
      : "Annotated outline",
  };
}

export function inSection(
  index: Index,
  outline: Outline,
  section: string,
  ids: string[],
) {
  const data = outline as ContextOutline;
  return ids.some((id) => {
    const direct = index.labels[id];
    if (direct && locate(index, direct)?.section === section) return true;
    // Some landmarks also occur in an introductory expansion. Keep the
    // original outline's explicit step association alongside that edition link.
    const step = id.startsWith("step:") ? id : data.passages[id]?.step;
    const key = step && data.steps[Number(step.slice(5)) - 1]?.section;
    if (key && index.labels[key])
      return locate(index, index.labels[key])?.section === section;
    return (
      (id === "appendix" || id.startsWith("appendix:")) &&
      index.labels["sec:examples"]?.id === section
    );
  });
}

export function contextualPrimers(
  primers: Primer[],
  index: Index,
  outline: Outline,
  section: string,
  label?: string,
) {
  const exact = label ? primers.filter((p) => p.needed_at.includes(label)) : [];
  const others = primers.filter(
    (p) =>
      !exact.includes(p) && inSection(index, outline, section, p.needed_at),
  );
  return [...exact, ...others];
}
