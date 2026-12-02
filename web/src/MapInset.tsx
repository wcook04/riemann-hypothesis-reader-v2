import { lazy, Suspense } from "react";
import type { Kind } from "./map/model";
export type MapMatch = {
  kind: Kind;
  id: string;
  basis: "exact" | "surrounding" | "section";
  via: string;
  records?: string[];
};
export type MapInsetProps = {
  section?: string;
  label?: string;
  owner?: string;
  anchor?: string;
  record?: string;
  declaration?: string;
  maps?: MapMatch[];
};
const MapPreview = lazy(() => import("./map/MapPreview"));
export function MapInset(props: MapInsetProps) {
  return (
    <Suspense fallback={null}>
      <MapPreview {...props} />
    </Suspense>
  );
}
