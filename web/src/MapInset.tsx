import { lazy, Suspense } from "react";
import type { Index } from "./api";
import type { Kind } from "./map/model";
import ProofOverview from "./map/ProofOverview";

export type MapMatch = {
  kind: Kind;
  id: string;
  basis: "exact" | "surrounding" | "section";
  via: string;
  records?: string[];
};
export type MapInsetProps = {
  index: Index;
  section?: string;
  label?: string;
  owner?: string;
  anchor?: string;
  record?: string;
  maps?: MapMatch[];
};

const MapPreview = lazy(() => import("./map/MapPreview"));

export function MapInset(props: MapInsetProps) {
  const { index, section, label, anchor } = props;
  const overview = (
    <ProofOverview index={index} section={section} label={label} compact={!!anchor} />
  );
  if (!anchor) return overview;
  return (
    <Suspense fallback={overview}>
      <MapPreview {...props} fallback={overview} />
    </Suspense>
  );
}
